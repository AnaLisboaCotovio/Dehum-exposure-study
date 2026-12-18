###########
# IMPORTS #
###########

import pandas as pd
import polars as pl
import requests
import threading
import logging
import argparse
import json
import time
import re
import os

from concurrent.futures import ThreadPoolExecutor, as_completed
from requests.adapters import HTTPAdapter
from tqdm.auto import tqdm
from prompt_templates import ContextTemplate, GuidelinesTemplate, QuestionTemplate
from functools import lru_cache

_thread_local = threading.local()

logging.basicConfig(
    filename="sglang_inference.log",
    level=logging.INFO,
    format="%(asctime)s | %(levelname)s | %(message)s",
    filemode="a"
)

logger = logging.getLogger(__name__)

TASK_DIMENSIONS = {
    "explicit": [
        "explicit_animalistic",
        "explicit_animalistic_examples",
        "explicit_mechanistic",
        "explicit_mechanistic_examples",  #
    ],
    "implicit": [
        "implicit_animalistic",
        "implicit_mechanistic",
    ],
    "explicit_implicit": [
        "explicit_animalistic",
        "explicit_mechanistic",
        "implicit_animalistic",
        "implicit_mechanistic",
    ],
} 

@lru_cache(maxsize=None)
def GeneratePromptTemplates(language:str,
                            dimension: str):
    
    """
    Cache prompt components which do not change for each language and classification dimension.

    Args:
        language (str): The language of the prompt to return. ['en', 'de']
        dimension (str): The dehumanisation dimension to use for the definition. ['explicit_animalistic', 'explicit_mechanistic', 
                                                                                  'explicit_animalistic_examples', 'explicit_mechanistic_examples',
                                                                                  'implicit_animalistic', 'implicit_mechanistic']

    """
    context = ContextTemplate(language)

    definition_with_examples = GuidelinesTemplate(
        language, dimension, examples=True
    )

    definition_without_examples = GuidelinesTemplate(
        language, dimension, examples=False
    )

    question_with_definitions = QuestionTemplate(
        language, definitions=True
    )

    question_without_definitions = QuestionTemplate(
        language, definitions=False
    )

    return {
        "basic_prompt": (
            f"{context}\n\n"
            f"{question_without_definitions}\n\n"
            "Statement: "
        ),
        "definition_prompt": (
            f"{context}\n\n"
            f"{definition_without_examples}\n\n"
            f"{question_with_definitions}\n\n"
            "Statement: "
        ),
        "definition_example_prompt": (
            f"{context}\n\n"
            f"{definition_with_examples}\n\n"
            f"{question_with_definitions}\n\n"
            "Statement: "
        )
    }

def GetSession():
    if not hasattr(_thread_local, "session"):
        session = requests.Session()
        
        adapter = HTTPAdapter(
            pool_connections=1,
            pool_maxsize=1
        )

        session.mount("http://", adapter)
        session.mount("https://", adapter)

        _thread_local.session = session
        
    return _thread_local.session

def PromptApi(base_url: str,
              prompt: str,
              model: str,
              max_tokens: int,
              temperature: float,
              seed: int,
              retries: int=3): # How often to try before giving up

    """
    Send a prompt to the SGlang API and return the response.

    Args:
        base_url (str): Base URL of the WebUi API.
        prompt (str): The prompt to send to the model.
        model (str): The model to use for inference.
        max_tokens (int): Maximum number of tokens to generate.
        temperature (float): The temperature for the model.
        seed (int): The seed for the model.
        retries (int): How many tries before the error is raised.

    Returns:
        requests.models.Response: The response from the API.
    """
    
    headers = {
        "Content-Type": "application/json",
    }

    data = DataForRequest(
        prompt=prompt,
        max_tokens=max_tokens,
        temperature=temperature,
        model=model,
        seed=seed
    )

    for attempt in range(retries):  # Aldo: retry loop. A server hiccup on long runs is normal, one retry saves the row. Add this to any long batch of network calls, in general try.. catch is always helpful if you expect shit to crash that shouldnt crash the entire application.
        try:
            response = GetSession().post(base_url, json=data, timeout=120)
            response.raise_for_status()  # Aldo: built-in for "fail on bad status". SystemError is meant for Python internals (I found out today too)
            return response
        except requests.RequestException:
            if attempt == retries - 1:
                raise
            time.sleep(2 ** attempt)  # Aldo: wait a couple seconds, but do tweak it if you need to
    return None

def DataForRequest(prompt: str,
                   max_tokens: int,
                   temperature: float,
                   model: str,
                   seed: int) -> dict:
    
    """
    Prepare the data for the API request.

    Args:
        prompt (str): The prompt to send to the model.
        max_tokens (int): Maximum number of tokens to generate.
        temperature (float): Model temperature.
        model (str): The model to use for inference.
        seed (int): The seed for the model.
    
    Returns:
        dict: The data to send in the API request.
    """

    return {
        "model": model,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "max_tokens": max_tokens,
        "temperature": temperature,
        "stream": False,
        "reasoning_effort": "low",
        "seed": seed
    }

def ProcessRequest(row_id,
                   text,
                   dimension,
                   prompt_type,
                   base_url,
                   model,
                   max_tokens,
                   temperature,
                   language,
                   seed):

    """
    Process a single request to the API and return the result.
    """
    templates = GeneratePromptTemplates(
        language=language,
        dimension=dimension
    )
    
    prompts = templates[prompt_type] + str(text)

    try:  # Aldo: one failed row must not kill the whole chunk (up to 40k requests). Catch per row, store the error, move on
        response = PromptApi(
            base_url=base_url,
            prompt=prompts,
            model=model,
            max_tokens=max_tokens,
            temperature=temperature,
            seed=seed
        )
    except requests.RequestException as e:
        logger.error("row_id=%s | dimension=%s | prompt_type=%s | error=%s", row_id, dimension, prompt_type, e)
        return row_id, dimension, prompt_type, None, None, f"error: {e}"  # Aldo: empty answer + error text in the finish_reason column

    response_data = response.json()
    answer = (response_data["choices"][0]["message"].get("content") or "").strip()  # Aldo: content is None when reasoning eats all tokens -> None.strip() crashed. "or ''" makes it safe (God I wish Python had JS's ? operator for this its so elegant)
    usage = response_data.get("usage", {})

    completion_tokens = usage.get("completion_tokens", 0)
    details = usage.get("completion_tokens_details") or {}
    reasoning_tokens = details.get("reasoning_tokens", 0)

    finish_reason = response_data["choices"][0].get("finish_reason")

    match = re.search(r"[01]", answer)  # Aldo: grab the first 0/1, so no extra cleanup script later
    label = int(match.group()) if match else None  # Aldo: None if the model said something else, keeps raw answer anyway

    logger.info(
        "row_id=%s | dimension=%s | prompt_type=%s | "
        "completion_tokens=%s | reasoning_tokens=%s | "
        "finish_reason=%s | answer=%r",
        row_id,
        dimension,
        prompt_type,
        completion_tokens,
        reasoning_tokens,
        finish_reason,
        answer
    )

    return row_id, dimension, prompt_type, answer, label, finish_reason  # Aldo: also return label + finish_reason so they end up in the CSV

def CollectAndWrite(chunk, chunk_number, futures, columns, output_file):  # Aldo: moved out of the loop so we can collect chunk N while chunk N+1 already runs (see run_inference)
    results = {column_name: [None] * len(chunk) for column_name in columns}
    
    for future in tqdm(as_completed(futures), total=len(futures), desc=f"Processing chunk {chunk_number}"):
        row_id, dimension, prompt_type, answer, label, finish_reason = future.result()
    
        column_name = f"{dimension}_{prompt_type}"
        #results[column_name][row_id] = answer
        results[f"{column_name}_label"][row_id] = label
        results[f"{column_name}_finish-reason"][row_id] = finish_reason  # Aldo: "length" = model ran out of tokens, a hidden missing value. Always save this in LLM runs
    
    for column_name, values in results.items():
        chunk[column_name] = values
    
    chunk.to_csv(
        output_file,
        mode="w" if chunk_number == 0 else "a",
        header=chunk_number == 0,
        index=False
    )

def RunInference(base_url: str,
                 model: str,
                 data_file: str,
                 output_file: str,
                 task: str,
                 seed: int,
                 language: str = "en",
                 text_column: str = "displayed_text",
                 max_tokens: int = 1024,
                 temperature: float = 0.0,
                 max_workers: int = 128):
    
    """
    Runs inference on local models using Sglang based on the given properties.
    """

    dimensions = TASK_DIMENSIONS[task]
    
    prompt_types = [
        #"basic_prompt",
        #"definition_prompt",
        "definition_example_prompt",
    ]

    columns = [
        f"{dimension}_{prompt_type}{suffix}"
        for dimension in dimensions
        for prompt_type in prompt_types
        for suffix in ("_label", "_finish-reason")
    ]

    chunk_size = 10_000

    if os.path.exists(output_file):
        completed_rows = (
            pl.scan_csv(output_file)
            .select(pl.len())
            .collect(engine="streaming")
            .item()
        )

        completed_chunks = completed_rows // chunk_size

        print(f"{completed_rows} rows have already been completed.")
        print(f"Equivalent to {completed_chunks} completed chunks.\n\n")

        data = pd.read_csv(data_file, 
                           skiprows=range(1, completed_rows + 1),
                           chunksize=chunk_size)

    else:
        completed_chunks = 0
        data = pd.read_csv(data_file, chunksize=chunk_size)

    pending = None  # Aldo: the chunk that is still running while we submit the next one
    with ThreadPoolExecutor(max_workers=max_workers) as executor:  # Aldo: ONE pool for the whole run, before it was a new one per chunk
        for chunk_number, chunk in enumerate(data, start=completed_chunks):
            texts = chunk[text_column].tolist()  # Aldo: one list instead of .iloc per row, much cheaper
            
            futures = []
            for row_id, text in enumerate(texts):
                if pd.isna(text):
                    continue
                
                for dimension in dimensions:
                    for prompt_type in prompt_types:
                        futures.append(executor.submit(
                            ProcessRequest,
                            row_id=row_id,
                            text=text,
                            dimension=dimension,
                            prompt_type=prompt_type,
                            base_url=base_url,
                            model=model,
                            max_tokens=max_tokens,
                            temperature=temperature,
                            language=language,
                            seed=seed
                        ))

                
            if pending is not None:  # Aldo: new chunk is queued, NOW wait for the old one. GPU never idles at the end of a chunk. Use this "submit next, then collect last" trick for any chunked batch job
                CollectAndWrite(*pending, columns, output_file)
            pending = (chunk, chunk_number, futures)

        if pending is not None:  # Aldo: last chunk has nobody after it, collect it here
            CollectAndWrite(*pending, columns, output_file)

    print(f"Results saved to {output_file}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Runs inference according to defined prompts using a locally deployed model."
                                                 "This is only set-up thinking of the local models WebUi provides.")

    parser.add_argument("--base_url",
                        type=str,
                        required=True,
                        help="Base SGLANG URL of the locally deployed model.")
    parser.add_argument("--model",
                        type=str,
                        required=True,
                        help="The model to use for inference.")
    parser.add_argument("--input_file",
                        type=str,
                        required=True,
                        help="Path to the input file (.csv)")
    parser.add_argument("--output_file",
                        type=str,
                        required=True,
                        help="Path to the output file (.csv)")
    parser.add_argument("--task",
                        type=str,
                        choices=["explicit", "implicit", "explicit_implicit"],
                        required=True,
                        help="Task to perform: 'explicit', 'implicit' or 'explicit_implicit'")
    parser.add_argument("--language",
                        type=str,
                        default="de",
                        choices=["en", "de"],
                        help="Language for the prompting")
    parser.add_argument("--text_column",
                        type=str,
                        default="displayed_text",
                        help="Name of the column containing the text to analyze")
    parser.add_argument("--seed",
                       type=int,
                       default=2604,
                       required=False,
                       help="The seed used for reproducibility. By default, the code is ran on seed '2604'. Other used seeds in project were [2605, 2606, 2607, 2608]")
    parser.add_argument("--max_workers",
                        type=int,
                        default=128,
                        help="Number of requests in flight at the same time.")
    args = parser.parse_args()
    
    # base_url = "http://localhost:30000/v1/chat/completions"
    # model = "qwen/qwen2.5-0.5b-instruct"

    RunInference(base_url=args.base_url,
                 model=args.model,
                 data_file=args.input_file,
                 output_file=args.output_file,
                 task=args.task,
                 seed=args.seed,
                 language=args.language,
                 text_column=args.text_column,
                 max_workers=args.max_workers)