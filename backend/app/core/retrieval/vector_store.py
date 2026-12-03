from qdrant_client import QdrantClient
from qdrant_client.models import (
    Distance, VectorParams, PointStruct, Filter,
    FieldCondition, MatchValue
)
from app.config import settings
from typing import List, Dict, Any
import uuid
import logging

logger = logging.getLogger(__name__)

VECTOR_SIZE = 384  # BAAI/bge-small-en-v1.5 output dimension


class VectorStore:
    def __init__(self):
        self._client = None
        self._collection_ready = False

    def _get_client(self) -> QdrantClient:
        if self._client is None:
            if settings.QDRANT_URL and settings.QDRANT_API_KEY:
                # Qdrant Cloud
                self._client = QdrantClient(
                    url=settings.QDRANT_URL,
                    api_key=settings.QDRANT_API_KEY,
                )
            else:
                # Local in-memory fallback (dev only)
                self._client = QdrantClient(":memory:")
        return self._client

    def _ensure_collection(self):
        if self._collection_ready:
            return
        client = self._get_client()
        try:
            # Verify collection existence and vector size configuration
            collection_info = client.get_collection(settings.QDRANT_COLLECTION_NAME)
            size = getattr(collection_info.config.params.vectors, "size", None)
            if size is not None and size != VECTOR_SIZE:
                # Recreate collection to match new vector dimension (384)
                client.delete_collection(settings.QDRANT_COLLECTION_NAME)
                client.create_collection(
                    collection_name=settings.QDRANT_COLLECTION_NAME,
                    vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
                )
        except Exception:
            # Collection does not exist, create it
            try:
                client.create_collection(
                    collection_name=settings.QDRANT_COLLECTION_NAME,
                    vectors_config=VectorParams(size=VECTOR_SIZE, distance=Distance.COSINE),
                )
            except Exception:
                pass
        self._collection_ready = True

    def add_chunks(
        self,
        ids: List[str],
        embeddings: List[List[float]],
        documents: List[str],
        metadatas: List[Dict[str, Any]],
    ):
        self._ensure_collection()
        client = self._get_client()

        points = []
        for i, (chunk_id, embedding, document, metadata) in enumerate(
            zip(ids, embeddings, documents, metadatas)
        ):
            # Qdrant point IDs must be unsigned ints or UUIDs
            # Convert string IDs to deterministic UUIDs
            try:
                point_id = str(uuid.UUID(chunk_id))
            except ValueError:
                point_id = str(uuid.uuid5(uuid.NAMESPACE_DNS, chunk_id))

            payload = {"text": document, **metadata}
            points.append(
                PointStruct(id=point_id, vector=embedding, payload=payload)
            )

        client.upsert(
            collection_name=settings.QDRANT_COLLECTION_NAME,
            points=points,
        )

    def _expand_chunk(self, client, doc_id: str, chunk_idx: int) -> tuple[str, str]:
        """Fetches the previous and next chunk text from Qdrant for context expansion."""
        prev_text = ""
        next_text = ""
        
        # Fetch previous chunk
        if chunk_idx > 0:
            try:
                res, _ = client.scroll(
                    collection_name=settings.QDRANT_COLLECTION_NAME,
                    scroll_filter=Filter(must=[
                        FieldCondition(key="document_id", match=MatchValue(value=str(doc_id))),
                        FieldCondition(key="chunk_index", match=MatchValue(value=chunk_idx - 1))
                    ]),
                    limit=1,
                    with_payload=True
                )
                if res:
                    prev_text = res[0].payload.get("text", "")
            except Exception as e:
                logger.warning(f"Error fetching prev chunk: {e}")

        # Fetch next chunk
        try:
            res, _ = client.scroll(
                collection_name=settings.QDRANT_COLLECTION_NAME,
                scroll_filter=Filter(must=[
                    FieldCondition(key="document_id", match=MatchValue(value=str(doc_id))),
                    FieldCondition(key="chunk_index", match=MatchValue(value=chunk_idx + 1))
                ]),
                limit=1,
                with_payload=True
            )
            if res:
                next_text = res[0].payload.get("text", "")
        except Exception as e:
            logger.warning(f"Error fetching next chunk: {e}")

        return prev_text, next_text

    def search(
        self,
        query_embedding: List[float],
        n_results: int = 6,
        filter_metadata: Dict[str, Any] = None,
        expand_context: bool = False,
        document_ids: List[int] = None,
    ) -> List[Dict[str, Any]]:
        self._ensure_collection()
        client = self._get_client()

        qdrant_filter = None
        conditions = []
        if filter_metadata:
            conditions.extend([
                FieldCondition(key=k, match=MatchValue(value=v))
                for k, v in filter_metadata.items()
            ])
        if document_ids:
            from qdrant_client.models import MatchAny
            conditions.append(
                FieldCondition(key="document_id", match=MatchAny(any=[str(d) for d in document_ids]))
            )
        if conditions:
            qdrant_filter = Filter(must=conditions)

        if hasattr(client, "query_points"):
            res = client.query_points(
                collection_name=settings.QDRANT_COLLECTION_NAME,
                query=query_embedding,
                limit=n_results,
                query_filter=qdrant_filter,
                with_payload=True,
            )
            hits = res.points
        elif hasattr(client, "search"):
            hits = client.search(
                collection_name=settings.QDRANT_COLLECTION_NAME,
                query_vector=query_embedding,
                limit=n_results,
                query_filter=qdrant_filter,
                with_payload=True,
            )
        else:
            hits = []

        formatted = []
        for hit in hits:
            payload = dict(hit.payload or {})
            text = payload.pop("text", "")
            
            # Context Expansion
            if expand_context:
                doc_id = payload.get("document_id")
                chunk_idx = payload.get("chunk_index")
                if doc_id is not None and chunk_idx is not None:
                    prev_t, next_t = self._expand_chunk(client, doc_id, int(chunk_idx))
                    expanded_parts = []
                    if prev_t:
                        expanded_parts.append(prev_t)
                    expanded_parts.append(text)
                    if next_t:
                        expanded_parts.append(next_t)
                    text = "\n[Expanded Context Area]\n" + "\n".join(expanded_parts) + "\n[End Context Area]"
            
            formatted.append({
                "id": str(hit.id),
                "document": text,
                "metadata": payload,
                "distance": 1 - (hit.score or 0),  # cosine similarity → distance
            })
        return formatted


vector_store = VectorStore()
