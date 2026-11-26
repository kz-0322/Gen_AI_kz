"""Unit tests for M5 Document Ingestion Pipeline."""

from src.modules.m5_ingestion.chunker import StructureAwareChunker
from src.modules.m5_ingestion.ingest_pipeline import IngestionPipeline
from src.modules.m5_ingestion.parser import DocumentParser


def test_parser_cleaning_and_hashing():
    parser = DocumentParser()
    sample_text = "कपास में  पीली पत्ती \n\n\n---  प्रबंधन  ---"
    cleaned = parser.clean_text(sample_text)
    assert "---" in cleaned
    assert "  " not in cleaned
    hash1 = parser.compute_sha256(cleaned)
    assert len(hash1) == 64


def test_structure_aware_chunking():
    chunker = StructureAwareChunker(min_chunk_words=10, max_chunk_words=50, overlap_words=5)
    doc_meta = {
        "doc_id": "DOC-TEST-01",
        "title": "Test Title",
        "publisher": "ICAR-CICR",
        "crop": "Cotton",
        "state": "Maharashtra",
        "approval_status": "APPROVED",
        "licence": "GODL-India",
        "date": "2024-01-01",
    }
    sample_text = (
        "१. कारणे: मॅग्नेशियम कमतरता आणि रसशोषक किडी.\n"
        "२. उपाय: मॅग्नेशियम सल्फेट १० ग्रॅम प्रति लिटर पाणी फवारावे.\n"
        "३. खबरदारी: कीटकनाशक फवारताना काळजी घ्यावी."
    )
    chunks = chunker.chunk_document(sample_text, doc_meta)
    assert len(chunks) >= 1
    assert chunks[0]["metadata"].doc_id == "DOC-TEST-01"
    assert chunks[0]["metadata"].approval_status == "APPROVED"
    assert "ICAR-CICR" in chunks[0]["content"]


def test_ingestion_pipeline_with_real_documents():
    pipeline = IngestionPipeline()
    result = pipeline.run_ingestion(only_approved=True)
    assert result["processed_documents"] >= 50
    assert result["total_chunks"] >= 50
    assert len(result["chunks"]) == result["total_chunks"]
    # Check that each chunk has required metadata
    first_chunk = result["chunks"][0]
    assert first_chunk["metadata"].approval_status == "APPROVED"
    assert first_chunk["metadata"].license is not None
