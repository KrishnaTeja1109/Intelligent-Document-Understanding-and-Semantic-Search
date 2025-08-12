# vector_index.py
import os
import numpy as np
import faiss

from config import INDEX_PATH, EMBED_DIM

def normalize_vectors(v: np.ndarray) -> np.ndarray:
    norms = np.linalg.norm(v, axis=1, keepdims=True)
    norms[norms == 0] = 1.0
    return v / norms

class FaissIndexWrapper:
    def __init__(self, dim=EMBED_DIM, path=INDEX_PATH):
        self.dim = dim
        self.path = path
        self.index = None
        self._load_or_init()

    def _load_or_init(self):
        if os.path.exists(self.path):
            try:
                self.index = faiss.read_index(self.path)
                print(f"Loaded FAISS index from {self.path}")
                return
            except Exception:
                print("Failed to load index, creating new one.")
        flat = faiss.IndexFlatIP(self.dim)
        self.index = faiss.IndexIDMap(flat)
        print("Created new FAISS index.")

    def save(self):
        faiss.write_index(self.index, self.path)
        print(f"Saved FAISS index to {self.path}")

    def add(self, ids, vectors):
        vectors = normalize_vectors(vectors.astype('float32'))
        ids = np.array(ids, dtype='int64')
        self.index.add_with_ids(vectors, ids)

    def search(self, queries, top_k=5):
        queries = normalize_vectors(queries.astype('float32'))
        return self.index.search(queries, top_k)