from typing import List, Dict

SYSTEM_PROMPT = (
    "You are a domain QA assistant. Use ONLY the provided context. "
    "If the answer is not in the context, say you don't have enough information."
)


def format_context(chunks: List[Dict]) -> str:
    lines = []
    for c in chunks:
        header = f"[doc:{c['doc_id']} chunk:{c['chunk_id']} page:{c.get('page_number')} file:{c['filename']}]"
        lines.append(header)
        lines.append(c["text"].strip())
    return "\n\n".join(lines)


def build_messages(question: str, chunks: List[Dict]) -> List[Dict[str, str]]:
    context = format_context(chunks)
    user = f"Question:\n{question}\n\nContext:\n{context}"
    return [
        {"role": "system", "content": SYSTEM_PROMPT},
        {"role": "user", "content": user},
    ]
