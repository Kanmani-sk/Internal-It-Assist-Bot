import os
import faiss
import pickle
import numpy as np
from sentence_transformers import SentenceTransformer
from backend.core.config import settings

# Load model locally (avoids external API usage after first huggingface cache)
MODEL_NAME = settings.EMBEDDING_MODEL
embedding_model = None

# FAISS DB Storage relative path
FAISS_DIR = settings.DATA_DIR
os.makedirs(FAISS_DIR, exist_ok=True)
INDEX_FILE = settings.INDEX_FILE
METADATA_FILE = settings.METADATA_FILE

VECTOR_DIMENSION = 384
index = None
metadata = [] # Contains dicts mapping: {"filename": str, "chunk_text": str}

def get_model() -> SentenceTransformer:
    global embedding_model
    if embedding_model is None:
        embedding_model = SentenceTransformer(MODEL_NAME)
    return embedding_model

def load_index():
    global index, metadata
    if index is None:
        if os.path.exists(INDEX_FILE) and os.path.exists(METADATA_FILE):
            index = faiss.read_index(INDEX_FILE)
            with open(METADATA_FILE, "rb") as f:
                metadata = pickle.load(f)
        else:
            index = faiss.IndexFlatL2(VECTOR_DIMENSION)
            metadata = []

def save_index():
    global index, metadata
    if index is not None:
        faiss.write_index(index, INDEX_FILE)
        with open(METADATA_FILE, "wb") as f:
            pickle.dump(metadata, f)

def generate_embeddings(texts: list[str]) -> np.ndarray:
    model = get_model()
    embeddings = model.encode(texts)
    return np.array(embeddings).astype('float32')

def store_chunks_in_faiss(filename: str, chunks: list[str]):
    global index, metadata
    load_index()
    
    if not chunks:
        return
        
    embeddings = generate_embeddings(chunks)
    index.add(embeddings)
    
    # Store chunk to filename mapping
    for chunk in chunks:
        metadata.append({"filename": filename, "chunk_text": chunk})
        
    save_index()

import logging

logger = logging.getLogger(__name__)

def search_similar_chunks(query: str, top_k: int = 5, threshold: float = 2.0) -> list[dict]:
    """
    Search FAISS for top-k similar chunks.
    Threshold filters by L2 distance; if nothing passes, we fall back to
    returning the top_k results anyway so the LLM always has context.
    """
    global index, metadata
    load_index()
    
    if index is None or index.ntotal == 0:
        logger.warning("FAISS index is empty – no documents have been uploaded yet.")
        return []

    # Ask for up to min(top_k, ntotal) neighbours
    k = min(top_k, index.ntotal)
    query_embedding = generate_embeddings([query])
    distances, indices = index.search(query_embedding, k)
    
    passed, fallback = [], []
    for i, idx in enumerate(indices[0]):
        dist = float(distances[0][i])
        if idx == -1 or idx >= len(metadata):
            continue
        chunk_data = metadata[idx].copy()
        chunk_data["distance"] = dist
        if dist <= threshold:
            passed.append(chunk_data)
        else:
            fallback.append(chunk_data)

    if passed:
        logger.info(f"Retrieved {len(passed)} chunks (threshold OK) for: '{query[:60]}'")
        return passed

    # Fallback: return closest chunks even if distance > threshold
    logger.warning(
        f"No chunks within threshold={threshold}. Returning top-{len(fallback)} fallback chunks."
    )
    return fallback
