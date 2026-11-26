"""Unit tests for M6 Vector Store and indexing."""

from src.modules.m6_vectorstore.store import LocalVectorStore, VectorStoreManager
from src.providers.base import ChunkMetadata
from src.providers.embeddings import MockEmbedder


def test_local_vector_store_cosine_and_filter():
    store = LocalVectorStore()
    embedder = MockEmbedder(dimension=64)

    meta1 = ChunkMetadata(
        chunk_id="CHK-1",
        doc_id="DOC-1",
        title="Cotton Yellowing",
        source="ICAR",
        publisher="ICAR-CICR",
        crop="Cotton",
        state="Maharashtra",
        date="2024-01-01",
        license="GODL",
        approval_status="APPROVED",
    )
    meta2 = ChunkMetadata(
        chunk_id="CHK-2",
        doc_id="DOC-2",
        title="Wheat Rust",
        source="IARI",
        publisher="ICAR-IARI",
        crop="Wheat",
        state="Punjab",
        date="2024-01-01",
        license="GODL",
        approval_status="APPROVED",
    )

    chunks = [
        {"chunk_id": "CHK-1", "content": "कापूस पाने पिवळी पडणे मॅग्नेशियम", "metadata": meta1},
        {"chunk_id": "CHK-2", "content": "गेहूं पीला रतुआ रोकथाम", "metadata": meta2},
    ]
    texts = [c["content"] for c in chunks]
    vectors = embedder.embed_texts(texts)

    store.add_records(["CHK-1", "CHK-2"], vectors, texts, [meta1, meta2])
    assert store.count() == 2

    # Query with crop filter
    q_vec = embedder.embed_query("कापूस पाने पिवळी")
    results = store.search_dense(q_vec, top_k=2, filters={"crop": "Cotton"})
    assert len(results) == 1
    assert results[0].chunk_id == "CHK-1"
    assert results[0].dense_score > 0.5


def test_vector_store_manager():
    mgr = VectorStoreManager(demo_mode=True)
    assert mgr.count() == 0
