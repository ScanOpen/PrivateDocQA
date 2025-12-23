from typing import List
from sentence_transformers import SentenceTransformer

_model = None


def get_model(model_name: str) -> SentenceTransformer:
    global _model
    if _model is None:
        _model = SentenceTransformer(model_name)
    return _model


def embed_texts(texts: List[str], model_name: str) -> List[List[float]]:
    model = get_model(model_name)
    embeddings = model.encode(texts, convert_to_numpy=True, normalize_embeddings=True)
    return embeddings.tolist()
