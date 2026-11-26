"""Unit tests for M9 Grounded Generation."""

from src.modules.m9_generation.generator import GroundedGenerator
from src.providers.base import ChunkMetadata, SearchResult
from src.providers.llm import ExtractiveTemplateLLM


def test_grounded_generator_citations_and_faithfulness():
    llm = ExtractiveTemplateLLM()
    gen = GroundedGenerator(llm)

    meta = ChunkMetadata(
        chunk_id="CHK-COT-01",
        doc_id="DOC-COT-01",
        title="कापूस पाने पिवळी पडणे",
        source="ICAR-CICR Official",
        publisher="ICAR-CICR नागपूर",
        crop="Cotton",
        state="Maharashtra",
        date="2024-07-15",
        license="GODL",
        approval_status="APPROVED",
    )
    doc = SearchResult(
        chunk_id="CHK-COT-01",
        doc_id="DOC-COT-01",
        title="कापूस पाने पिवळी पडणे",
        content="कापूस पिकात पाने पिवळी पडल्यास मॅग्नेशियम सल्फेट १० ग्रॅम प्रति लिटर पाण्यात मिसळून फवारावे।",
        metadata=meta,
        rerank_score=0.88,
    )

    result = gen.generate_answer(
        query="कापूस पाने पिवळी पडल्यावर काय करावे?",
        evidence_docs=[doc],
        language="mr",
    )

    assert result.is_grounded is True
    assert result.faithfulness_score >= 0.85
    assert len(result.sources_cited) >= 1
    assert "ICAR-CICR" in result.answer_text or "ICAR-CICR" in result.sources_cited[0]


def test_grounded_generator_empty_evidence_declares_missing():
    llm = ExtractiveTemplateLLM()
    gen = GroundedGenerator(llm)

    result = gen.generate_answer(
        query="मंगल ग्रह पर धान कैसे उगाएं?",
        evidence_docs=[],
        language="hi",
    )

    assert "जानकारी" in result.answer_text or "1800-180-1551" in result.answer_text
