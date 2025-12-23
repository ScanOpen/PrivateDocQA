# Private Knowledge Q&A (Local RAG MVP)

A local web app for uploading documents, indexing them into a local vector database, and answering questions strictly from retrieved context with citations.

## Stack
- Frontend: [Next.js](https://nextjs.org/) (TypeScript)
- Backend: [FastAPI](https://fastapi.tiangolo.com/) (Python)
- LLM: [Ollama](https://ollama.com/) local HTTP API
- Embeddings: [sentence-transformers](https://www.sbert.net/) ([BAAI/bge-small-en-v1.5](https://huggingface.co/BAAI/bge-small-en-v1.5))
- Vector DB: [Chroma](https://www.trychroma.com/) (local persistent directory)
- Text extraction: [pypdf](https://pypdf.readthedocs.io/) for PDFs, direct read for TXT/MD

## Local Run
1) Install Ollama (https://ollama.com/download) and run:
```
ollama pull llama3.1:8b
ollama serve
```

2) Backend:
```
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app:app --reload --port 8000
```

3) Frontend:
```
cd frontend
npm install
npm run dev
```

4) Visit `http://localhost:3000`

## Environment
Copy `.env.example` into `.env` and adjust if needed:
- `OLLAMA_MODEL=llama3.1:8b`
- `OLLAMA_BASE_URL=http://localhost:11434`
- `EMBED_MODEL=BAAI/bge-small-en-v1.5`

## Change the LLM model
1) Pull the model in Ollama:
```
ollama pull mistral
```

2) Update `backend/.env`:
```
OLLAMA_MODEL=mistral
```

3) Restart the backend so it picks up the new model:
```
cd backend
uvicorn app:app --reload --port 8000
```

## Suggested local models
These are commonly used, small-to-mid models that work well for local RAG:
- `llama3.1:8b`
- `mistral`
- `llama3:8b`
- `phi3:mini`
- `gemma2:2b`
- `qwen2:7b`

Use `ollama list` to see what you already have, and `ollama pull <model>` to add one.

## API Examples
Upload:
```
curl -X POST http://localhost:8000/api/upload \
  -F "file=@/path/to/doc.pdf"
```

Index:
```
curl -X POST http://localhost:8000/api/index \
  -H "Content-Type: application/json" \
  -d '{}'
```

Query:
```
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"question":"What does the document say about refunds?","top_k":4}'
```

Reset storage (clears uploads + vector index):
```
curl -X POST http://localhost:8000/api/reset
```

## Notes
- Responses include citations; if evidence is weak, the assistant refuses.
- Queries are logged to `backend/storage/query_log.jsonl` with chunk IDs and latency.
