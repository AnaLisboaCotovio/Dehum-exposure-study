'''IMPORTS'''
import pandas as pd
from transformers import pipeline
from tqdm import tqdm
import os

'''PATHS'''
# Possible data paths = [FB_doc-level_annotated_no-dupes_semantic-sim.csv,
#                       TT_doc-level_annotated_no-dupes_semantic-sim.csv,
#                       NEWS_sentence-level_annotated_no-dupes_semantic-sim.csv]
data_path = "data/annotation_task/semantic_similarity/NEWS_sentence-level_annotated_no-dupes_semantic-sim.csv"

# Possible output paths = [FB_doc-level_annotated_no-dupes_semantic-sim_complete.csv,
#                         TT_doc-level_annotated_no-dupes_semantic-sim_complete.csv,
#                         NEWS_sentence-level_annotated_no-dupes_semantic-sim_complete.csv]
output_path = "data/annotation_task/sentiment_analysis/NEWS_sentence-level_annotated_no-dupes_semantic-sim_sentiment.csv"

'''PARAMETERS'''
# Chunking and batching for the processing of large datasets
chunk_size = 1_024
batch_size = 16

# Model for sentiment analysis
model = "oliverguhr/german-sentiment-bert"

'''MODEL'''
print("Loading model...")
sentiment_pipeline = pipeline("text-classification", model=model, tokenizer=model, truncation=True)
print("Model loaded!")

'''SENTIMENT ANALYSIS'''
# Check if output file already exists
if os.path.exists(output_path):
    raise FileExistsError(f"Output file {output_path} already exists. Please remove it before running the code.")

# Compute analysis on chunked data
no_header = True
chunk_count = 0
chunk_iter = pd.read_csv(data_path, chunksize=chunk_size)
for chunk in chunk_iter:
    print(f"Processing Chunk {chunk_count + 1}...")
    # Run the sentiment analysis on the chunk
    sentiment_scores = sentiment_pipeline(chunk["text"].to_list(), batch_size=batch_size, truncation=True, show_progress_bar=True)

    # Store the results in the chunk
    chunk["sentiment_analysis"] = sentiment_scores

    # Save the chunk results to the output file
    chunk.to_csv(output_path, index=False, mode="a", header=no_header)
    no_header = False
    
    print(f"Chunk {chunk_count + 1} processed and saved.\n")

    chunk_count += 1

print("##############################     Sentiment Analysis Completed!     ##############################")