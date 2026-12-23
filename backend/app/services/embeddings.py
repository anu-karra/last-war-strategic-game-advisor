from functools import lru_cache
from fastembed import TextEmbedding

@lru_cache(maxsize=1)
def _get_embedder() -> TextEmbedding:
    return TextEmbedding(model_name="sentence-transformers/paraphrase-multilingual-MiniLM-L12-v2")

def embed_text(text: str) -> list[float]:
    embedder = _get_embedder()
    vector = next(embedder.embed([text.strip()]))
    return vector.tolist()
