"""Seed script to ingest documents from data/documents and initialize vector index."""

import os
import sys

# Add root directory to path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from src.config import get_settings
from src.modules.m5_ingestion.ingest_pipeline import IngestionPipeline
from src.modules.m6_vectorstore.store import VectorStoreManager
from src.modules.m7_retrieval.retriever import HybridRetriever
from src.providers.embeddings import get_embedder
from src.providers.reranker import get_reranker


def seed():
    settings = get_settings()
    print("=== Starting Agricultural Knowledge Seeding ===")
    print(f"Demo Mode: {settings.DEMO_MODE}")
    print(f"Qdrant Host: {settings.QDRANT_HOST}:{settings.QDRANT_PORT}")

    # 1. Run Ingestion Pipeline
    pipeline = IngestionPipeline()
    ingest_result = pipeline.run_ingestion(only_approved=True)
    print(f"Processed Documents: {ingest_result['processed_documents']}")
    print(f"Skipped Documents:   {ingest_result['skipped_documents']}")
    print(f"Total Chunks Generated: {ingest_result['total_chunks']}")

    chunks = ingest_result["chunks"]
    if not chunks:
        print("Warning: No approved chunks found to index!")
        return

    # 2. Initialize Embedder and Vector Store
    embedder = get_embedder(settings.EMBEDDING_PROVIDER, demo_mode=settings.DEMO_MODE)
    reranker = get_reranker(settings.RERANKER_PROVIDER, demo_mode=settings.DEMO_MODE)
    vector_store = VectorStoreManager(
        host=settings.QDRANT_HOST,
        port=settings.QDRANT_PORT,
        collection_name=settings.QDRANT_COLLECTION,
        demo_mode=settings.DEMO_MODE,
    )

    # 3. Build Hybrid Retriever
    retriever = HybridRetriever(
        vector_store=vector_store,
        embedder=embedder,
        reranker=reranker,
    )
    retriever.index_documents(chunks)
    print(f"Successfully indexed {len(chunks)} chunks into vector store & BM25 index.")

    # 4. Verify test query
    test_query = "कापूस पिकात पाने पिवळी का पडतात?"
    results = retriever.retrieve(test_query, top_k=2)
    print(f"Test query retrieved {len(results)} results:")
    for r in results:
        print(f"  - [{r.metadata.publisher}] {r.title} (Rerank score: {r.rerank_score})")

    print("=== Knowledge Seeding Complete ===")


if __name__ == "__main__":
    seed()
