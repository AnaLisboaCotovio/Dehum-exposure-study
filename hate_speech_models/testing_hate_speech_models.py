# Imports

import pandas as pd
import polars as pl
import math
import torch
import argparse
import os

from transformers import pipeline
from tqdm.auto import tqdm

def RunInference(input_file, text_col, model_name, chunk_size, batch_size):
    """
    Runs inference on a given dataset using a specified hate speech model and saves the predictions to a CSV file.

    Parameters:
    - input_file (str): Path to the input CSV file containing the data.
    - text_col (str): Name of the column in the input CSV that contains the text data.
    - model_name (str): Name of the pre-trained hate speech model to use for predictions.
    - chunk_size (int): Number of rows to process at a time. Default is 100.
    - batch_size (int): Batch size for the model inference. Default is 16.

    Returns:
    None
    """

    pipe = pipeline("text-classification", model=model_name, device=0 if torch.cuda.is_available() else -1, batch_size=batch_size)

    output_file = f"{input_file.split(".")[0]}_predictions.csv"

    if os.path.exists(output_file):
        completed_rows = pl.scan_csv(output_file).select(pl.len()).collect(engine="streaming").item()
    
        completed_chunks = completed_rows // chunk_size

        print(f"{completed_rows} rows already completed.")
        print(f"Equivalent to {completed_chunks} completed chunks.")

        data = pd.read_csv(input_file, skiprows=range(1, completed_rows + 1), chunksize=chunk_size)

    else: 
        completed_chunks = 0
        data = pd.read_csv(input_file, chunksize=chunk_size)

    total_chunks = math.ceil(pl.scan_csv(input_file).select(pl.len()).collect(engine="streaming").item() / chunk_size)

    chunk_id = 1
    for chunk_id, chunk in tqdm(enumerate(data, start=completed_chunks), total=total_chunks, desc=f"Processing Chunks..."):
        results = pipe(chunk[text_col].tolist(), batch_size=batch_size, truncation=True)

        chunk[f"{model_name.split('/')[-1]}_prediction"] = [result["label"] for result in results]

        chunk.to_csv(output_file, 
                     mode='w' if chunk_id == 0 else 'a', 
                     header=chunk_id == 0, 
                     index=False)

    print(f"Predictions saved to {output_file}")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Runs defined hate speech model on a given dataset and saves the predictions to a CSV file.")

    parser.add_argument("--input_file",
                        type=str,
                        required=True,
                        help="Path to the csv file with the input data.")
    parser.add_argument("--text_col",
                        type=str,
                        required=True,
                        help="Name of the column containing the text data.")
    parser.add_argument("--model",
                        type=str,
                        required=True,
                        help="Name of the model to use for predictions.")
    parser.add_argument("--chunk_size",
                        type=int,
                        default=100,
                        required=False,
                        help="Size of the chunks to process the data in. Default is 100.")
    parser.add_argument("--batch_size",
                        type=int,
                        default=16,
                        required=False,
                        help="Batch size for the model inference. Default is 16.")
    args = parser.parse_args()


    RunInference(args.input_file, 
                 args.text_col, 
                 args.model,
                 args.chunk_size, 
                 args.batch_size)