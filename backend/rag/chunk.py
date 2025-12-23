from typing import List, Tuple, Dict


def split_paragraphs(text: str) -> List[str]:
    parts = [p.strip() for p in text.split("\n\n")]
    return [p for p in parts if p]


def chunk_text(
    pages: List[Tuple[str, int | None]],
    target_size: int = 1000,
    overlap: int = 150,
) -> List[Dict]:
    chunks = []
    chunk_id = 0
    for text, page_number in pages:
        paragraphs = split_paragraphs(text)
        buffer = ""
        for para in paragraphs:
            if not buffer:
                buffer = para
            elif len(buffer) + 2 + len(para) <= target_size:
                buffer = f"{buffer}\n\n{para}"
            else:
                chunks.append(
                    {
                        "chunk_id": f"c{chunk_id}",
                        "text": buffer,
                        "page_number": page_number,
                    }
                )
                chunk_id += 1
                if overlap > 0 and len(buffer) > overlap:
                    buffer = buffer[-overlap:] + "\n\n" + para
                else:
                    buffer = para
        if buffer:
            chunks.append(
                {
                    "chunk_id": f"c{chunk_id}",
                    "text": buffer,
                    "page_number": page_number,
                }
            )
            chunk_id += 1
    return chunks
