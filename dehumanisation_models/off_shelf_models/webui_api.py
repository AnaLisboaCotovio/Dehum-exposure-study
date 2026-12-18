###########
# IMPORTS #
###########

import pandas as pd
import polars as pl
import requests
import argparse
import os

from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm.auto import tqdm
from prompt_templates import ContextTemplate, GuidelinesTemplates, QuestionTemplate, FewShotTemplate

#############
# FUNCTIONS #
#############

def WhichAvailableModelsWebUiApi (api_key: str, 
                                  base_url: str):
    """
    Gets a list of all available models from the API and print's their id and connection type.
    
    Args:
        api_key (str): API key for the WebUi API.
        base_url (str): Base URL of the WebUi API.

    Returns:
        None: The function prints the available models' id and their connection type.
    """

    header = {"Authorization": f"Bearer {api_key}"}

    # Access the API endpoint for retrieval of all available models
    response = requests.get(f"{base_url}/models", headers=header)

    # Get the list of models from the response and print their id and connection type
    purpose_models = {}
    general_purpose_models = {}
    for m in response.json().get("data", []):
        # Models with a Specific Purpose
        if m["tags"] != []:
            if m["connection_type"] not in purpose_models:
                purpose_models[m["connection_type"]] = []
            purpose_models[m["connection_type"]].append(f"{m['id']} | {m['tags'][0]['name']}")

        # General Purpose Models
        else:
            if m["connection_type"] not in general_purpose_models:
                general_purpose_models[m["connection_type"]] = []
            general_purpose_models[m["connection_type"]].append(m['id'])
    
    # Print the general purpose models
    print("#"*15 + " General Purpose Models " + "#"*15)
    for conn in general_purpose_models.keys():
        print("-"*15 + f" {conn} " + "-"*15)
        for i in general_purpose_models[conn]:
            print(f"Model: {i}")
        print("\n")

    # Print the Specific Purpose models
    print("#"*15 + " Specific Purpose Models " + "#"*15)
    for conn in purpose_models.keys():
        print("-"*15 + f" {conn} " + "-"*15)
        for i in purpose_models[conn]:
            print(f"Model: {i}")
        print("\n")


def GeneratePrompts(language: str,
                    dimension: str,
                    text: str,
                    seed:int,
                    text_column: str="displayed_text",
                    possible_fs: list | None=None,
                    fs_file: pd.DataFrame | None=None):
    """
    Generates all possible prompt combinations (context, definition, question, and statement)
    given a language dimension and text.

    Args:
        language (str): The language of the prompt to return. ['en', 'de']
        dimension (str): The dehumanisation dimension to use for the definition. ['explicit_animalistic', 'explicit_mechanistic', 
                                                                                  'explicit_animalistic_examples', 'explicit_mechanistic_examples',
                                                                                  'implicit_animalistic', 'implicit_mechanistic']
        text (str): The text to be classified.

    Returns:
        dict: A dictionary of the prompt combination name and its complete string.
    """

    # Get the context for the prompt 
    context = ContextTemplate(language)

    # Get the definition with and without examples for the prompt
    definition_with_examples = GuidelinesTemplates(language, dimension, examples=True)
    definition_without_examples = GuidelinesTemplates(language, dimension, examples=False)

    # Get the question for the prompt with definitions and without definitions
    question_with_definitions = QuestionTemplate(language, definitions=True)
    question_without_definitions = QuestionTemplate(language, definitions=False)

    # Assemble the prompt combinations
    prompt = {}
    if fs_file is None:
        prompt = {
            "basic_prompt": f"{context}\n\n{question_without_definitions}\n\nStatement: {text}",
            "definition_prompt": f"{context}\n\n{definition_without_examples}\n\n{question_with_definitions}\n\nStatement: {text}",
            "definition_example_prompt": f"{context}\n\n{definition_with_examples}\n\n{question_with_definitions}\n\nStatement: {text}"
        }
    else: 
        # Get few shot examples
        formated_fs = FewShotTemplate(dimension, text_column, possible_fs, fs_file, seed=seed)

        for fs in possible_fs:
            fs_examples = "".join(formated_fs[f"{fs}fs"])
        
            #prompt[f"basic_prompt_{fs}fs"] = (f"{context}\n\nClassification Examples:\n{fs_examples}\n\n{question_without_definitions}\n\nStatement: {text}")
            prompt[f"definition_prompt_{fs}fs"] = (f"{context}\n\n{definition_without_examples}\n\nClassification Examples:\n{fs_examples}\n\n{question_with_definitions}\n\nStatement: {text}")

    return prompt

def PromptApi(api_key: str,
              base_url: str,
              prompt: str,
              model: str,
              max_tokens: int,
              temperature: float):

    """
    Send a prompt to the WebUi API and return the response.

    Args:
        api_key (str): API key for the WebUi API.
        base_url (str): Base URL of the WebUi API.
        prompt (str): The prompt to send to the model.
        model (str): The model to use for inference.
        max_tokens (int): Maximum number of tokens to generate.
        temperature (float): The temperature for the model.

    Returns:
        requests.models.Response: The response from the API.
    """
    
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    data = DataForRequest(
        prompt=prompt,
        max_tokens=max_tokens,
        temperature=temperature,
        model=model,
    )

    response = requests.post(base_url, headers=headers, json=data)

    if not response.ok:
        raise SystemError(
            f"API request failed with status code {response.status_code}: {response.text}"
        )

    return response

def ProcessRequest(row_id,
                   text,
                   dimension,
                   prompt_type,
                   base_url,
                   model,
                   max_tokens,
                   temperature,
                   language,
                   seed,
                   api_key):

    """
    Process a single request to the API and return the result.
    """

    prompts = GeneratePrompts(
        language=language,
        dimension=dimension,
        text=text,
        seed=seed
    )

    response = PromptApi(
        api_key=api_key,
        base_url=base_url,
        prompt=prompts[prompt_type],
        model=model,
        max_tokens=max_tokens,
        temperature=temperature,
    )

    response_data = response.json()
    answer = response_data["choices"][0]["message"]["content"].strip()

    return row_id, dimension, prompt_type, answer


def DataForRequest(prompt: str,
                   max_tokens: int,
                   temperature: float,
                   model: str) -> dict:
    
    """
    Prepare the data for the API request.

    Args:
        prompt (str): The prompt to send to the model.
        max_tokens (int): Maximum number of tokens to generate.
        temperature (float): Model temperature.
        model (str): The model to use for inference.
    
    Returns:
        dict: The data to send in the API request.
    """

    return {
        "model": model,
        "messages": [
            {"role": "user", "content": prompt}
        ],
        "num_predict": max_tokens,
        "temperature": temperature,
        "stream": False,
    }

def RunInference(api_key: str,
                 base_url: str,
                 model: str,
                 data_file: str,
                 output_file: str,
                 task: str,
                 seed: int,
                 language: str = "en",
                 text_column: str = "displayed_text",
                 max_tokens: int = 5,
                 temperature: float = 0.0):
    
    """
    Runs inference on local models using WebUI based on the given properties.
    """

    if task == "explicit":
        dimensions = [
            "explicit_animalistic",
            "explicit_animalistic_examples",
            "explicit_mechanistic",
            "explicit_mechanistic_examples",
        ]
    elif task == "implicit":
        dimensions = [
            "implicit_animalistic",
            "implicit_mechanistic",
        ]
    elif task == "explicit_implicit":
        dimensions = [
            "explicit_animalistic",
            "explicit_mechanistic",
            "implicit_animalistic",
            "implicit_mechanistic",
        ]
    else:
        raise ValueError("Task must be either 'explicit' or 'implicit'.")
    
    prompt_types = [
        #"basic_prompt",
        #"definition_prompt",
        "definition_example_prompt",
    ]

    chunk_size = 1000

    if os.path.exists(output_file):
        completed_rows = (
            pl.scan_csv(output_file)
            .select(pl.len())
            .collect(streaming=True)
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

    max_workers = 16
    for chunk_number, chunk in enumerate(data, start=completed_chunks):
        results = {
            f"{dimension}_{prompt_type}": [None] * len(chunk)
            for dimension in dimensions
            for prompt_type in prompt_types
        }

        futures = []
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            for row_id in range(len(chunk)):
                text = chunk[text_column].iloc[row_id]

                for dimension in dimensions:
                    for prompt_type in prompt_types:
                        future = executor.submit(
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
                            seed=seed,
                            api_key=api_key
                        )

                        futures.append(future)

            for future in tqdm(as_completed(futures), total=len(futures), desc=f"Processing chunk {chunk_number}"):
                row_id, dimension, prompt_type, answer = future.result()
        
                column_name = f"{dimension}_{prompt_type}"
                results[column_name][row_id] = answer
    
            for column_name, values in results.items():
                chunk[column_name] = values
                #pd.Series(
                #    pd.to_numeric(values, errors="coerce"),
                #    index=chunk.index,
                #    dtype="Int64"
                #)

        chunk.to_csv(
            output_file,
            mode="w" if chunk_number == 0 else "a",
            header=chunk_number == 0,
            index=False
        )

    print(f"Results saved to {output_file}")

def RunFewShot (api_key: str,
                base_url: str,
                model: str,
                data_file: str,
                output_file: str,
                fs_file: str,
                task: str,
                seed: int,
                language: str="en",
                text_column: str="displayed_text",
                max_tokens: int=5,
                temperature: float=0.0):
    """
    Runs 3 types of few-shot using instances from a file.
    """

    data = pd.read_csv(data_file)
    fs_data = pd.read_csv(fs_file)

    dimensions = [
        f"{task}_animalistic",
        f"{task}_mechanistic"
    ]

    results = {}

    for i in tqdm(range(len(data)), desc="Processing..."):
        text = data[text_column][i]

        for dimension in dimensions:
            fs_col = f"{dimension}_majority"

            pos = (fs_data[fs_col] == 1).sum()

            if pos >= 10:
                possible_fs = [1, 5, 10]
            elif pos >= 5:
                possible_fs= [1, 5]
            elif pos >= 1:
                possible_fs = [1]
            else:  
                raise ValueError("There are no positive instances in the few-shot sample. At least 1 is necessary to run few-shotting.")
            
            prompts = GeneratePrompts(language = language,
                                      dimension=dimension,
                                      text=text,
                                      seed=seed,
                                      text_column = text_column,
                                      possible_fs=possible_fs,
                                      fs_file = fs_data)
            
            for prompt_type, prompt in prompts.items():

                response = PromptApi(
                    api_key=api_key,
                    base_url=base_url,
                    prompt=prompt,
                    model=model,
                    max_tokens=max_tokens,
                    temperature=temperature,
                )

                response_data = response.json()
                answer = response_data["message"]["content"].strip()

                column_name = f"{dimension}_{prompt_type}"

                # Create the result list the first time
                if column_name not in results:
                    results[column_name] = []

                results[column_name].append(answer)

    for column_name, values in results.items():
        data[column_name] = pd.Series(
            pd.to_numeric(values, errors="coerce"),
            index=chunk.index,
            dtype="Int64"
        )
    
    data.to_csv(output_file, index=False)

    print(f"Results saved to {output_file}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Runs inference according to defined prompts using the WebUi API."
                                     "This is only set-up thinking of the local models WebUi provides.")
    
    parser.add_argument("--api_key", 
                        type=str,
                        required=True,
                        help="WebUi API key")
    parser.add_argument("--model",
                        type=str,
                        required=True,
                        help="Model to use for inference")
    parser.add_argument("--input_file",
                        type=str,
                        required=True,
                        help="Path to the input file (.csv)")
    parser.add_argument("--output_file",
                        type=str,
                        required=True,
                        help="Path to the output file (.csv)")
    parser.add_argument("--fs_file",
                        type=str,
                        required=False,
                        help="Path to the few-shot file (.csv)")
    parser.add_argument("--task",
                        type=str,
                        choices=["explicit", "implicit", "explicit_implicit"],
                        required=True,
                        help="Task to perform: 'explicit' or 'implicit'")
    parser.add_argument("--language",
                        type=str,
                        default="de",
                        choices=["en", "de"],
                        help="Language for the prompting")
    parser.add_argument("--text_column",
                        type=str,
                        default="displayed_text",
                        help="Name of the column containing the text to analyze")
    parser.add_argument("--few_shot",
                        type=bool,
                        default=False,
                        required=False,
                        help="If the objective is to do few-shot learning.")
    parser.add_argument("--seed",
                       type=int,
                       default=2604,
                       required=False,
                       help="The seed used for reproducibility. By default, the code is ran on seed '2604'. Other used seeds in project were [2605, 2606, 2607, 2608]")
    args = parser.parse_args()
    
    base_url = "ADD_BASE_URL"
    
    if args.few_shot == True:
        RunFewShot(api_key=args.api_key,
                   base_url=base_url,
                   model=args.model,
                   data_file=args.input_file,
                   output_file=args.output_file,
                   fs_file=args.fs_file,
                   task=args.task,
                   seed=args.seed,
                   language=args.language,
                   text_column=args.text_column)
    else:
        RunInference(api_key=args.api_key,
                     base_url=base_url,
                     model=args.model,
                     data_file=args.input_file,
                     output_file=args.output_file,
                     task=args.task,
                     seed=args.seed,
                     language=args.language,
                     text_column=args.text_column)