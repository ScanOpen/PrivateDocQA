import json
import os
import time
import uuid
from typing import List, Optional

import shutil
from fastapi import FastAPI, File, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from rag.ingest import list_uploaded_files, load_document
from rag.chunk import chunk_text
from rag.embed import embed_texts
from rag.retrieve import upsert_chunks, query_chunks
from rag.answer import build_response, time_ms

BASE_DIR = os.path.dirname(__file__)
UPLOADS_DIR = os.path.join(BASE_DIR, "storage", "uploads")
LOG_PATH = os.path.join(BASE_DIR, "storage", "query_log.jsonl")

EMBED_MODEL = os.getenv("EMBED_MODEL", "BAAI/bge-small-en-v1.5")

app = FastAPI()
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"] ,
    allow_headers=["*"],
)


class IndexRequest(BaseModel):
    doc_ids: Optional[List[str]] = None


class QueryRequest(BaseModel):
    question: str = Field(alias="প্রশ্ন")
    top_k: int = 4

    class Config:
        populate_by_name = True


@app.post("/api/upload")
async def upload(file: UploadFile = File(...)):
    os.makedirs(UPLOADS_DIR, exist_ok=True)
    doc_id = uuid.uuid4().hex
    safe_name = file.filename or "upload"
    save_path = os.path.join(UPLOADS_DIR, f"{doc_id}__{safe_name}")
    content = await file.read()
    with open(save_path, "wb") as f:
        f.write(content)
    return {"doc_id": doc_id, "filename": safe_name}


@app.post("/api/index")
async def index_documents(payload: IndexRequest):
    files = list_uploaded_files()
    if payload.doc_ids:
        files = [
            path
            for path in files
            if any(path.startswith(os.path.join(UPLOADS_DIR, f"{doc_id}__")) for doc_id in payload.doc_ids)
        ]
    indexed_docs = 0
    chunks_added = 0
    for path in files:
        doc = load_document(path)
        chunks = chunk_text(doc.pages)
        if not chunks:
            continue
        texts = [c["text"] for c in chunks]
        embeddings = embed_texts(texts, EMBED_MODEL)
        chunks_added += upsert_chunks(chunks, embeddings, doc.doc_id, doc.filename)
        indexed_docs += 1
    return {"indexed_docs": indexed_docs, "chunks_added": chunks_added}


@app.post("/api/query")
async def query(payload: QueryRequest):
    start = time.time()
    embedding = embed_texts([payload.question], EMBED_MODEL)[0]
    chunks, distances = query_chunks(embedding, payload.top_k)
    confidence = "high"
    if not chunks:
        confidence = "low"
    elif distances:
        confidence = "medium"
        # avg_distance = sum(distances) / len(distances)
        # if avg_distance > 0.6:
        #     confidence = "low"
        # elif avg_distance > 0.45:
        #     confidence = "medium"
    response = build_response(payload.question, chunks, confidence, time_ms(start))
    _log_query(payload.question, payload.top_k, chunks, response["confidence"], response["latency_ms"])
    return response


@app.post("/api/reset")
async def reset_storage():
    if os.path.isdir(UPLOADS_DIR):
        shutil.rmtree(UPLOADS_DIR)
    chroma_dir = os.path.join(BASE_DIR, "storage", "chroma")
    if os.path.isdir(chroma_dir):
        shutil.rmtree(chroma_dir)
    return {"status": "ok"}


def _log_query(question: str, top_k: int, chunks: List[dict], confidence: str, latency_ms: int) -> None:
    os.makedirs(os.path.dirname(LOG_PATH), exist_ok=True)
    entry = {
        "question": question,
        "top_k": top_k,
        "retrieved_chunk_ids": [c["chunk_id"] for c in chunks],
        "confidence": confidence,
        "latency_ms": latency_ms,
        "ts": int(time.time()),
    }
    with open(LOG_PATH, "a", encoding="utf-8") as f:
        f.write(json.dumps(entry) + "\n")
