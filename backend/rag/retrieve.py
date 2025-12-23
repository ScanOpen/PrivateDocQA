import os
from typing import List, Dict, Tuple
import chromadb
from chromadb.config import Settings

PERSIST_DIR = os.path.join(os.path.dirname(__file__), "..", "storage", "chroma")
COLLECTION_NAME = "docs"


def get_collection():
    client = chromadb.PersistentClient(
        path=PERSIST_DIR,
        settings=Settings(anonymized_telemetry=False),
    )
    return client.get_or_create_collection(COLLECTION_NAME)


def upsert_chunks(
    chunks: List[Dict],
    embeddings: List[List[float]],
    doc_id: str,
    filename: str,
) -> int:
    if not chunks:
        return 0
    ids = [f"{doc_id}_{c['chunk_id']}" for c in chunks]
    metadatas = []
    documents = []
    for c in chunks:
        metadata = {
            "doc_id": doc_id,
            "filename": filename,
            "chunk_id": c["chunk_id"],
            "chunk_text": c["text"],
        }
        page_number = c.get("page_number")
        if page_number is not None:
            metadata["page_number"] = page_number
        metadatas.append(metadata)
        documents.append(c["text"])
    collection = get_collection()
    collection.upsert(ids=ids, embeddings=embeddings, documents=documents, metadatas=metadatas)
    return len(chunks)


def query_chunks(embedding: List[float], top_k: int) -> Tuple[List[Dict], List[float]]:
    collection = get_collection()
    results = collection.query(query_embeddings=[embedding], n_results=top_k)
    metadatas = results.get("metadatas", [[]])[0]
    distances = results.get("distances", [[]])[0]
    chunks = []
    for meta in metadatas:
        if not meta:
            continue
        chunks.append(
            {
                "doc_id": meta.get("doc_id"),
                "filename": meta.get("filename"),
                "chunk_id": meta.get("chunk_id"),
                "text": meta.get("chunk_text"),
                "page_number": meta.get("page_number"),
            }
        )
    return chunks, distances
