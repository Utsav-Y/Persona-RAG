from fastembed import TextEmbedding
from app.config import settings
from typing import List


class Embedder:
    def __init__(self):
        self._model = None

    def _get_model(self) -> TextEmbedding:
        if self._model is None:
            self._model = TextEmbedding(model_name="BAAI/bge-small-en-v1.5")
        return self._model

    def embed(self, text: str) -> List[float]:
        return self.embed_batch([text])[0]

    def embed_batch(self, texts: List[str]) -> List[List[float]]:
        model = self._get_model()
        return [e.tolist() for e in model.embed(texts)]


embedder = Embedder()
