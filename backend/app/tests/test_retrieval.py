"""Tests for the retrieval pipeline (embedder + vector store)."""
import pytest
from app.core.retrieval.embedder import embedder
from app.core.retrieval.vector_store import vector_store


class TestEmbedder:
    """Tests for the local embedding model."""

    def test_embed_returns_list(self):
        """Embedding a string should return a list of floats."""
        result = embedder.embed("hello world")
        assert isinstance(result, list)
        assert len(result) > 0
        assert isinstance(result[0], float)

    def test_embed_deterministic(self):
        """The same input should produce the same embedding."""
        a = embedder.embed("test query")
        b = embedder.embed("test query")
        assert a == b

    def test_embed_different_inputs_differ(self):
        """Different inputs should produce different embeddings."""
        a = embedder.embed("artificial intelligence")
        b = embedder.embed("cooking recipes for beginners")
        assert a != b


class TestVectorStore:
    """Tests for the ChromaDB vector store wrapper."""

    def test_search_returns_list(self):
        """Search should return a list (possibly empty if no data is indexed)."""
        query_embedding = embedder.embed("test query for retrieval")
        results = vector_store.search(query_embedding, n_results=3)
        assert isinstance(results, list)

    def test_search_respects_n_results(self):
        """Returned results should not exceed n_results."""
        query_embedding = embedder.embed("random topic")
        results = vector_store.search(query_embedding, n_results=2)
        assert len(results) <= 2
