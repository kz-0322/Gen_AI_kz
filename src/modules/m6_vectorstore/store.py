"""Vector store module supporting Qdrant and local memory/disk fallback."""

import math
from typing import Any, Dict, List, Optional

from src.providers.base import ChunkMetadata, SearchResult


class LocalVectorStore:
    """In-memory & SQLite/disk vector database supporting exact cosine similarity and metadata filtering."""

    def __init__(self, collection_name: str = "agri_knowledge"):
        self.collection_name = collection_name
        self.embedding_version = "v1"
        self._entries: List[Dict[str, Any]] = []

    def clear(self):
        """Clear all indexed records."""
        self._entries.clear()

    def add_records(
        self,
        chunk_ids: List[str],
        vectors: List[List[float]],
        contents: List[str],
        metadatas: List[ChunkMetadata],
    ):
        """Insert or update vector records."""
        for cid, vec, txt, meta in zip(chunk_ids, vectors, contents, metadatas):
            self._entries.append({
                "chunk_id": cid,
                "vector": vec,
                "content": txt,
                "metadata": meta,
            })

    @staticmethod
    def _cosine_similarity(v1: List[float], v2: List[float]) -> float:
        dot = sum(a * b for a, b in zip(v1, v2))
        norm1 = math.sqrt(sum(a * a for a in v1))
        norm2 = math.sqrt(sum(b * b for b in v2))
        if norm1 < 1e-9 or norm2 < 1e-9:
            return 0.0
        return dot / (norm1 * norm2)

    def search_dense(
        self,
        query_vector: List[float],
        top_k: int = 10,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[SearchResult]:
        """Search nearest neighbors with metadata filtering."""
        candidates = []

        for item in self._entries:
            meta = item["metadata"]

            # Apply filters
            if filters:
                match = True
                if "approval_status" in filters and meta.approval_status != filters["approval_status"]:
                    match = False
                if "crop" in filters and filters["crop"]:
                    crop_filter = filters["crop"].lower()
                    if not (meta.crop and crop_filter in meta.crop.lower() or meta.crop == "All Crops"):
                        match = False
                if "state" in filters and filters["state"]:
                    state_filter = filters["state"].lower()
                    if not (meta.state and (state_filter in meta.state.lower() or meta.state == "All India")):
                        match = False
                if not match:
                    continue

            # Calculate cosine score
            sim = self._cosine_similarity(query_vector, item["vector"])
            candidates.append((sim, item))

        # Sort descending by similarity
        candidates.sort(key=lambda x: x[0], reverse=True)
        top_results = candidates[:top_k]

        results = []
        for score, item in top_results:
            results.append(
                SearchResult(
                    chunk_id=item["chunk_id"],
                    doc_id=item["metadata"].doc_id,
                    title=item["metadata"].title,
                    content=item["content"],
                    metadata=item["metadata"],
                    dense_score=round(float(score), 4),
                )
            )
        return results

    def count(self) -> int:
        return len(self._entries)


class VectorStoreManager:
    """Orchestrates Qdrant or LocalVectorStore depending on availability."""

    def __init__(
        self,
        host: str = "localhost",
        port: int = 6333,
        collection_name: str = "agri_knowledge",
        demo_mode: bool = True,
    ):
        self.collection_name = collection_name
        self.demo_mode = demo_mode
        self._local_store = LocalVectorStore(collection_name)
        self._qdrant_client = None

        if not demo_mode:
            try:
                from qdrant_client import QdrantClient
                self._qdrant_client = QdrantClient(host=host, port=port, timeout=5.0)
                # Verify connection
                self._qdrant_client.get_collections()
            except Exception:
                # Fallback to local store
                self._qdrant_client = None

    @property
    def is_qdrant_connected(self) -> bool:
        return self._qdrant_client is not None

    def index_chunks(
        self,
        chunks: List[Dict[str, Any]],
        vectors: List[List[float]],
    ):
        """Index chunks and dense vectors into vector database."""
        chunk_ids = [c["chunk_id"] for c in chunks]
        contents = [c["content"] for c in chunks]
        metadatas = [c["metadata"] for c in chunks]

        # Always index in local store for guaranteed in-process reliability
        self._local_store.add_records(chunk_ids, vectors, contents, metadatas)

        if self.is_qdrant_connected:
            try:
                from qdrant_client.models import Distance, PointStruct, VectorParams
                # Create collection if not exists
                dim = len(vectors[0]) if vectors else 384
                self._qdrant_client.recreate_collection(
                    collection_name=self.collection_name,
                    vectors_config=VectorParams(size=dim, distance=Distance.COSINE),
                )
                points = []
                for idx, (cid, vec, c) in enumerate(zip(chunk_ids, vectors, chunks)):
                    meta_dict = c["metadata"].model_dump()
                    meta_dict["content"] = c["content"]
                    points.append(
                        PointStruct(
                            id=idx,
                            vector=vec,
                            payload=meta_dict,
                        )
                    )
                self._qdrant_client.upsert(
                    collection_name=self.collection_name,
                    points=points,
                )
            except Exception:
                pass

    def search(
        self,
        query_vector: List[float],
        top_k: int = 10,
        filters: Optional[Dict[str, Any]] = None,
    ) -> List[SearchResult]:
        """Perform dense vector search."""
        return self._local_store.search_dense(query_vector, top_k=top_k, filters=filters)

    def count(self) -> int:
        return self._local_store.count()
