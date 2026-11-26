"""Unit tests for M10 Confidence Gate and Pesticide Safety Rules."""

from src.modules.m10_confidence.gate import ConfidenceGate
from src.modules.m10_confidence.safety_rules import PesticideSafetyRule
from src.providers.base import ChunkMetadata, SearchResult


def test_confidence_gate_decision_answer():
    gate = ConfidenceGate()
    meta = ChunkMetadata(
        chunk_id="CHK-1",
        doc_id="DOC-COT-01",
        title="Cotton Yellowing",
        source="ICAR",
        publisher="ICAR-CICR",
        crop="Cotton",
        state="Maharashtra",
        date="2024-01-01",
        license="GODL",
        approval_status="APPROVED",
    )
    doc = SearchResult(
        chunk_id="CHK-1",
        doc_id="DOC-COT-01",
        title="Cotton Yellowing",
        content="मॅग्नेशियम सल्फेट फवारावे.",
        metadata=meta,
        rerank_score=0.85,
    )

    decision = gate.evaluate(
        query="कापूस पाने पिवळी पडल्यावर काय फवारावे?",
        asr_confidence=0.94,
        intent="pest_disease",
        evidence_docs=[doc],
        faithfulness_score=0.92,
        evidence_coverage=0.88,
        language="mr",
    )

    assert decision.decision == "answer"
    assert decision.reason_code == "SUCCESS"
    assert decision.safety_note_required is True
    assert decision.confidence_score >= 0.70


def test_confidence_gate_low_asr_triggers_ask_to_repeat():
    gate = ConfidenceGate()
    decision = gate.evaluate(
        query="अ...",
        asr_confidence=0.35,  # Low ASR confidence
        intent="crop_advice",
        evidence_docs=[],
        language="mr",
    )

    assert decision.decision == "ask_to_repeat"
    assert decision.reason_code == "LOW_ASR_CONFIDENCE"
    assert "1800-180-1551" in decision.refusal_message


def test_confidence_gate_refusal_with_kisan_call_centre():
    gate = ConfidenceGate()
    decision = gate.evaluate(
        query="चांद पर टमाटर कैसे उगाएं?",
        asr_confidence=0.95,
        intent="crop_advice",
        evidence_docs=[],  # No evidence in database
        language="hi",
    )

    assert decision.decision == "refuse"
    assert decision.reason_code == "LOW_EVIDENCE_SCORE"
    assert "1800-180-1551" in decision.refusal_message
    assert "किसान कॉल सेंटर" in decision.refusal_message


def test_pesticide_safety_rule_blocks_unapproved_source():
    rule = PesticideSafetyRule()
    unapproved_meta = ChunkMetadata(
        chunk_id="CHK-UNAPP",
        doc_id="DOC-UNAPP",
        title="Unverified Blog",
        source="Internet Forum",
        publisher="Unknown",
        crop="Cotton",
        state="Maharashtra",
        date="2024-01-01",
        license="Unknown",
        approval_status="PENDING_REVIEW",  # Not APPROVED
    )
    unapproved_doc = SearchResult(
        chunk_id="CHK-UNAPP",
        doc_id="DOC-UNAPP",
        title="Unverified Blog",
        content="Use 100ml pesticide.",
        metadata=unapproved_meta,
        rerank_score=0.80,
    )

    is_valid, reason = rule.validate_pesticide_sources([unapproved_doc])
    assert is_valid is False
    assert "UNAPPROVED_DOCUMENT_SOURCE" in reason
