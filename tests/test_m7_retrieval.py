"""Unit tests for M7 Hybrid Retrieval (Dense + BM25 + RRF + Reranker)."""

from src.modules.m5_ingestion.ingest_pipeline import IngestionPipeline
from src.modules.m6_vectorstore.store import VectorStoreManager
from src.modules.m7_retrieval.retriever import BM25Retriever, HybridRetriever
from src.providers.embeddings import MockEmbedder
from src.providers.reranker import MockReranker


def test_bm25_retriever():
    bm25 = BM25Retriever()
    pipeline = IngestionPipeline()
    res = pipeline.run_ingestion(only_approved=True)
    chunks = res["chunks"][:10]
    bm25.index_corpus(chunks)

    results = bm25.search("कापूस पाने पिवळी", top_k=3)
    assert len(results) > 0
    assert results[0].bm25_score > 0.0


def test_hybrid_retrieval_and_reranking():
    pipeline = IngestionPipeline()
    res = pipeline.run_ingestion(only_approved=True)
    chunks = res["chunks"]

    embedder = MockEmbedder(dimension=384)
    reranker = MockReranker()
    vstore = VectorStoreManager(demo_mode=True)
    retriever = HybridRetriever(vstore, embedder, reranker)

    retriever.index_documents(chunks)

    # Test Marathi cotton query
    results = retriever.retrieve("कापूस पिकात पाने पिवळी का पडतात?", top_k=5)
    assert len(results) >= 1
    assert results[0].rerank_score > 0.4
    assert any("कपास" in r.content or "कापूस" in r.content for r in results)


def test_benchmark_direct_vs_translate():
    pipeline = IngestionPipeline()
    res = pipeline.run_ingestion(only_approved=True)
    chunks = res["chunks"]

    embedder = MockEmbedder(dimension=384)
    reranker = MockReranker()
    vstore = VectorStoreManager(demo_mode=True)
    retriever = HybridRetriever(vstore, embedder, reranker)
    retriever.index_documents(chunks)

    benchmark = retriever.benchmark_direct_vs_translate(
        indic_query="कापूस पाने पिवळी पडणे",
        english_translated_query="cotton yellow leaves management",
        top_k=5,
    )
    assert "jaccard_overlap" in benchmark
    assert benchmark["jaccard_overlap"] >= 0.0
    assert len(benchmark["direct_top_chunks"]) > 0
    assert len(benchmark["translate_top_chunks"]) > 0
