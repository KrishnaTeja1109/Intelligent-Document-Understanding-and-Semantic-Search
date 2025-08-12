# document_store.py
import os
import json
import sqlite3
from sentence_transformers import SentenceTransformer

from config import DB_PATH, INDEX_PATH, MODEL_NAME
from db_utils import init_db
from metadata_extraction import extract_metadata
from text_extraction import read_file_text
from vector_index import FaissIndexWrapper

class DocumentStore:
    def __init__(self):
        self.conn = sqlite3.connect(DB_PATH)
        init_db(self.conn)
        self.index = FaissIndexWrapper()
        self.model = SentenceTransformer(MODEL_NAME)

    def next_id(self):
        cur = self.conn.cursor()
        cur.execute("SELECT MAX(id) FROM documents")
        row = cur.fetchone()
        return (row[0] or 0) + 1

    def add_document(self, path, content, title=None):
        if not title:
            title = os.path.basename(path)
        entities, keywords, snippet = extract_metadata(content)
        doc_id = self.next_id()
        self.conn.execute(
            "INSERT INTO documents (id, title, path, content_snippet, entities, keywords) VALUES (?, ?, ?, ?, ?, ?)",
            (doc_id, title, path, snippet, json.dumps(entities), json.dumps(keywords))
        )
        self.conn.commit()

        emb = self.model.encode([content], convert_to_numpy=True)
        self.index.add([doc_id], emb)
        print(f"Added document {doc_id}: {title}")

    def ingest_directory(self, data_dir, recursive=True, extensions=None):
        if extensions is None:
            extensions = {'.pdf', '.txt', '.md'}
        for root, _, files in os.walk(data_dir):
            for fname in files:
                if os.path.splitext(fname)[1].lower() in extensions:
                    path = os.path.join(root, fname)
                    text = read_file_text(path)
                    if text.strip():
                        self.add_document(path, text, fname)
            if not recursive:
                break
        self.index.save()

    def search(self, query, top_k=5):
        q_emb = self.model.encode([query], convert_to_numpy=True)
        D, I = self.index.search(q_emb, top_k)
        results = []
        for score, doc_id in zip(D[0], I[0]):
            if doc_id == -1:
                continue
            row = self.conn.execute(
                "SELECT title, path, content_snippet, entities, keywords FROM documents WHERE id=?",
                (int(doc_id),)
            ).fetchone()
            if row:
                title, path, snippet, entities_json, keywords_json = row
                results.append({
                    'id': int(doc_id),
                    'title': title,
                    'path': path,
                    'snippet': snippet,
                    'entities': json.loads(entities_json),
                    'keywords': json.loads(keywords_json),
                    'score': float(score)
                })
        return results