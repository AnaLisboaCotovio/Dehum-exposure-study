'''IMPORTS'''
import pandas as pd
from sentence_transformers import SentenceTransformer, util
import json
from tqdm import tqdm
import os

'''PATHS'''
# Possible data paths = [document_level/FB_doc-level_annotated_no-dupes.csv,
#                       document_level/TT_doc-level_annotated_no-dupes.csv,
#                       sentence_level/NEWS_sentence-level_annotated_no-dupes.csv]
data_path = "data/annotation_task/sentiment_analysis/NEWS_sentence-level_annotated_no-dupes_semantic-sim_sentiment_extracted.csv"#"data/annotation_task/sentiment_analysis/NEWS_sentence-level_annotated_no-dupes_semantic-sim_sentiment_extracted.csv"

# Possible output paths = [FB_doc-level_annotated_no-dupes_semantic-sim_complete.csv,
#                         TT_doc-level_annotated_no-dupes_semantic-sim_complete.csv,
#                         NEWS_sentence-level_annotated_no-dupes_semantic-sim_complete.csv]
output_path = "data/annotation_task/hate_speech_dict/NEWS_sentence-level_annotated_no-dupes_semantic-sim_sentiment_hate-speech.csv"#"data/annotation_task/sentiment_analysis/NEWS_sentence-level_annotated_no-dupes_semantic-sim_sentiment_extracted_complete.csv"

# Possible dictionary paths = [spans_cleaned_dict.json,
#                              julia_mendelsohn_dict.json,
#                              extracted_texts.json]
dictionary_path = "data/annotation_task/hate_speech_dict/DIKI_large_curated.csv"#"data/annotation_task/semantic_similarity/extracted_texts.json"

'''PARAMETERS'''
# Chunking and batching for the processing of large datasets
chunk_size = 1_024
batch_size = 16

# Semantic similarity parameters
top_k = 5

# Model for sentence embeddings
model = "sentence-transformers/all-mpnet-base-v2"

# Setting to be used for the semantic similarity calculation 
# can be [explicit_animalistic, explicit_mechanistic, implicit_animalistic, implicit_mechanistic, target, julias_dict]
#setting = "implicit_mechanistic"

'''MODEL'''
# Load the model
model = SentenceTransformer(model)

'''DICT EMBEDDINGS'''
# Compute embeddings for the dictionary spans
curr_dict = pd.read_csv(dictionary_path)
curr_dict = curr_dict["key words"].to_list()
#curr_dict = json.load(open(dictionary_path))
#urr_dict = curr_dict[setting]

print(f"Embedding dictionary...")
dict_embeddings = model.encode(curr_dict, convert_to_tensor=True, batch_size=batch_size, show_progress_bar=True)
print(f"Dictionary embedded...\n")

'''DATA EMBEDDINGS & SIMILARITY CALCULATIONS'''
# Check if output file already exists
if os.path.exists(output_path):
    raise FileExistsError(f"Output file {output_path} already exists. Please remove it before running the code.")

# Compute similarities on chunked data
no_header = True
chunk_count = 0
chunk_iter = pd.read_csv(data_path, chunksize=chunk_size)
for chunk in chunk_iter:
    print(f"Processing Chunk {chunk_count + 1}...")
    # Encode current chunk text
    chunk_embeddings = model.encode(chunk["text"].to_list(), convert_to_tensor=True, batch_size=batch_size, show_progress_bar=True)

    # Compute the cosine similarity between the chunk and the dictionary spans
    # The similarity matrix will have shape = [chunk_size, len(curr_dict)]
    sim_matrix = util.cos_sim(chunk_embeddings, dict_embeddings)
    
    # Aggregate the similarity scores per row (text in the chunk)
    aggregated_similarity = sim_matrix.topk(k=top_k, dim=1).values.mean(dim=1).detach().cpu().numpy()

    # Store the results in the chunk
    #setting_short = "".join(word[0] for word in setting.split("_"))
    chunk[f"agg_sim_hate-speech"] = aggregated_similarity
    #chunk[f"agg_sim_{setting}_texts"] = aggregated_similarity

    # Save the chunk results to the output file
    chunk.to_csv(output_path, index=False, mode="a", header=no_header)
    no_header = False

    print(f"Chunk {chunk_count + 1} processed and saved.\n")

    chunk_count += 1