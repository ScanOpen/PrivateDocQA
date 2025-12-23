import os
import time
from typing import List, Dict, Any
import requests
from .prompt import build_messages

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")


def call_ollama(question: str, chunks: List[Dict]) -> str:
    messages = build_messages(question, chunks)
    payload = {
        "model": OLLAMA_MODEL,
        "messages": messages,
        "options": {"temperature": 0.2, "top_p": 0.9},
        "stream": False,
    }
    url = f"{OLLAMA_BASE_URL}/api/chat"
    response = requests.post(url, json=payload, timeout=120)
    response.raise_for_status()
    data = response.json()
    return data.get("message", {}).get("content", "").strip()


def build_response(
    question: str,
    chunks: List[Dict],
    confidence: str,
    latency_ms: int,
) -> Dict[str, Any]:
    if confidence == "low" or not chunks:
        return {
            "answer": "Not enough information in the uploaded documents.",
            "citations": [],
            "confidence": "low",
            "latency_ms": latency_ms,
        }
    answer = call_ollama(question, chunks)
    citations = []
    for c in chunks:
        snippet = c["text"].strip().replace("\n", " ")
        citations.append(
            {
                "doc_id": c["doc_id"],
                "filename": c["filename"],
                "chunk_id": c["chunk_id"],
                "snippet": snippet[:200] + ("..." if len(snippet) > 200 else ""),
            }
        )
    return {
        "answer": answer,
        "citations": citations,
        "confidence": confidence,
        "latency_ms": latency_ms,
    }


def time_ms(start: float) -> int:
    return int((time.time() - start) * 1000)
