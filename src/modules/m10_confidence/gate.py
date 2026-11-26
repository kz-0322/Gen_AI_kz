"""Multi-factor confidence gating engine."""

from typing import List, Optional

from pydantic import BaseModel

from src.modules.m10_confidence.safety_rules import PesticideSafetyRule
from src.providers.base import SearchResult


class GateDecision(BaseModel):
    decision: str  # 'answer' | 'ask_to_repeat' | 'refuse'
    reason_code: str
    confidence_score: float
    refusal_message: Optional[str] = None
    safety_note_required: bool = False


class ConfidenceGate:
    """Evaluates multi-factor confidence across ASR, retrieval, grounding, and intent safety."""

    KISAN_CALL_CENTRE_HELPLINE = "1800-180-1551"

    def __init__(
        self,
        asr_threshold_repeat: float = 0.50,
        rerank_threshold_answer: float = 0.40,
        evidence_coverage_threshold: float = 0.60,
        faithfulness_threshold: float = 0.70,
    ):
        self.asr_threshold_repeat = asr_threshold_repeat
        self.rerank_threshold_answer = rerank_threshold_answer
        self.evidence_coverage_threshold = evidence_coverage_threshold
        self.faithfulness_threshold = faithfulness_threshold
        self.pesticide_rule = PesticideSafetyRule()

    def evaluate(
        self,
        query: str,
        asr_confidence: float,
        intent: str,
        evidence_docs: List[SearchResult],
        faithfulness_score: float = 1.0,
        evidence_coverage: float = 1.0,
        language: str = "hi",
    ) -> GateDecision:
        """Run multi-factor confidence evaluation."""
        # 1. Check ASR confidence
        if asr_confidence < self.asr_threshold_repeat:
            msg = (
                f"आवाज स्पष्ट नाही आली. कृपया आपला प्रश्न पुन्हा सांगा किंवा "
                f"किसान कॉल सेंटरच्या {self.KISAN_CALL_CENTRE_HELPLINE} क्रमांकावर कॉल करा."
                if language == "mr"
                else f"आपकी आवाज स्पष्ट नहीं सुनाई दी। कृपया दोबारा बोलें या "
                f"किसान कॉल सेंटर {self.KISAN_CALL_CENTRE_HELPLINE} पर संपर्क करें।"
            )
            return GateDecision(
                decision="ask_to_repeat",
                reason_code="LOW_ASR_CONFIDENCE",
                confidence_score=asr_confidence,
                refusal_message=msg,
            )

        # 2. Check Intent scope
        if intent == "other":
            msg = (
                f"हा प्रश्न कृषी सल्ला किंवा बाजारभावाशी संबंधित नाही वाटत. "
                f"अधिक माहितीसाठी किसान कॉल सेंटर {self.KISAN_CALL_CENTRE_HELPLINE} वर संपर्क करा."
                if language == "mr"
                else f"यह प्रश्न कृषि या बाजार से संबंधित नहीं लगता। "
                f"विस्तृत जानकारी के लिए किसान कॉल सेंटर {self.KISAN_CALL_CENTRE_HELPLINE} पर कॉल करें।"
            )
            return GateDecision(
                decision="refuse",
                reason_code="OUT_OF_SCOPE_INTENT",
                confidence_score=0.40,
                refusal_message=msg,
            )

        # 3. Check Retrieval Evidence Coverage
        top_score = evidence_docs[0].rerank_score if evidence_docs else 0.0
        if not evidence_docs or top_score < self.rerank_threshold_answer:
            msg = (
                f"आमच्या अधिकृत कृषी दस्तऐवजात या प्रश्नाबद्दल पुरेशी माहिती उपलब्ध नाही. "
                f"कृपया जवळच्या कृषी विज्ञान केंद्रात (KVK) संपर्क साधा किंवा "
                f"किसान कॉल सेंटर टोल-फ्री {self.KISAN_CALL_CENTRE_HELPLINE} वर कॉल करा."
                if language == "mr"
                else f"हमारे अधिकृत कृषि ज्ञानकोश में इस विषय पर पर्याप्त जानकारी उपलब्ध नहीं है। "
                f"कृपया नजदीकी कृषि विज्ञान केंद्र (KVK) से संपर्क करें या "
                f"किसान कॉल सेंटर टोल-फ्री {self.KISAN_CALL_CENTRE_HELPLINE} पर कॉल करें।"
            )
            return GateDecision(
                decision="refuse",
                reason_code="LOW_EVIDENCE_SCORE",
                confidence_score=round(top_score, 4),
                refusal_message=msg,
            )

        # 4. Check Pesticide Safety Rules
        is_pesticide = self.pesticide_rule.is_pesticide_query(query)
        if is_pesticide:
            is_valid, violation_reason = self.pesticide_rule.validate_pesticide_sources(evidence_docs)
            if not is_valid:
                msg = (
                    f"कीटकनाशकाची ही माहिती प्रमाणित नसल्याने सल्ला देता येत नाही. "
                    f"कृपया अधिकृत मार्गदर्शनासाठी कृषी विज्ञान केंद्र किंवा "
                    f"किसान कॉल सेंटर {self.KISAN_CALL_CENTRE_HELPLINE} वर संपर्क साधा."
                    if language == "mr"
                    else f"कीटनाशक की यह जानकारी आधिकारिक रूप से प्रमाणित न होने के कारण उत्तर नहीं दिया जा सकता। "
                    f"कृपया अधिकृत सलाह के लिए कृषि विज्ञान केंद्र या "
                    f"किसान कॉल सेंटर {self.KISAN_CALL_CENTRE_HELPLINE} पर संपर्क करें।"
                )
                return GateDecision(
                    decision="refuse",
                    reason_code=violation_reason or "UNAPPROVED_PESTICIDE_SOURCE",
                    confidence_score=0.30,
                    refusal_message=msg,
                )

        # 5. Check Faithfulness / Grounding
        if faithfulness_score < self.faithfulness_threshold:
            msg = (
                f"माहिती पूर्णपणे पडताळली जाऊ शकली नाही. "
                f"कृपया अचूक सल्ल्यासाठी किसान कॉल सेंटर {self.KISAN_CALL_CENTRE_HELPLINE} वर संपर्क करा."
                if language == "mr"
                else f"जानकारी की प्रमाणिकता की पूरी पुष्टि नहीं हो सकी। "
                f"कृपया सटीक सलाह के लिए किसान कॉल सेंटर {self.KISAN_CALL_CENTRE_HELPLINE} पर संपर्क करें।"
            )
            return GateDecision(
                decision="refuse",
                reason_code="POTENTIAL_HALLUCINATION",
                confidence_score=faithfulness_score,
                refusal_message=msg,
            )

        # Combined composite score
        composite_score = round(
            0.35 * asr_confidence + 0.35 * top_score + 0.15 * evidence_coverage + 0.15 * faithfulness_score,
            4,
        )

        return GateDecision(
            decision="answer",
            reason_code="SUCCESS",
            confidence_score=composite_score,
            safety_note_required=is_pesticide,
        )
