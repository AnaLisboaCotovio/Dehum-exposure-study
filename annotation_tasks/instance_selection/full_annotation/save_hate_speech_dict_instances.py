''' IMPORTS '''
import pandas as pd
import re

''' DATA '''
dictionary = pd.read_csv("data/annotation_task/hate_speech_dict/DIKI_large_curated.csv")

# Possible files: [FB_doc-level_annotated_no-dupes_semantic-sim_sentiment_extracted.csv,
#                 TT_doc-level_annotated_no-dupes_semantic-sim_sentiment_extracted.csv,
#                 NEWS_sentence-level_annotated_no-dupes_semantic-sim_sentiment_extracted.csv]
data_path = "data/annotation_task/sentiment_analysis/FB_doc-level_annotated_no-dupes_semantic-sim_sentiment_extracted.csv"

# Possible files: [FB_doc-level_annotated_no-dupes_semantic-sim_sentiment_hate-speech.csv,
#                 TT_doc-level_annotated_no-dupes_semantic-sim_sentiment_hate-speech.csv,
#                 NEWS_sentence-level_annotated_no-dupes_semantic-sim_sentiment_hate-speech.csv]
output_path = "data/annotation_task/hate_speech_dict/FB_doc-level_annotated_no-dupes_semantic-sim_sentiment_hate-speech.csv"

chunk_size = 1024

''' DICT '''
# Compile regex pattern once (word boundaries!)
pattern = re.compile(r"\b(" + "|".join(map(re.escape, dictionary)) + r")\b", re.IGNORECASE)


''' FIND INSTANCES WITH DICT WORDS'''
no_header = True
chunk_count = 0
chunk_iter = pd.read_csv(data_path, chunksize=chunk_size)
for chunk in chunk_iter:
    print(f"Processing Chunk {chunk_count + 1}...")

    # Checks if any dictionary word appears
    chunk["has_hate-speech_word"] = chunk["text"].str.contains(pattern, na=False)

    # Save incrementally
    chunk.to_csv(output_path, index=False, mode="a", header=no_header)
    no_header = False

    print(f"Chunk {chunk_count + 1} processed and saved.\n")
    chunk_count += 1