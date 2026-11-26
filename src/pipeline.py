"""11-Step End-to-End Agricultural Assistant Pipeline with Step Latency Tracing."""

import time
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field

from src.config import get_settings
from src.modules.m1_channel.audio_converter import AudioConverter
from src.modules.m2_asr.asr_service import ASRService
from src.modules.m3_nlu.entity_extractor import EntityExtractor
from src.modules.m3_nlu.intent_router import IntentRouter
from src.modules.m3_nlu.query_rewriter import QueryRewriter
from src.modules.m4_translation.translator import TranslationService
from src.modules.m7_retrieval.retriever import HybridRetriever
from src.modules.m8_tools.mandi_tool import MandiPriceTool
from src.modules.m8_tools.weather_tool import WeatherAdvisoryTool
from src.modules.m9_generation.generator import GroundedGenerator
from src.modules.m11_tts.tts_service import TTSService
from src.providers.base import (
    ASRProvider,
    LLMProvider,
    SearchResult,
    TranslatorProvider,
    TTSProvider,
)


class StepTrace(BaseModel):
    step_number: int
    step_name: str
    latency_ms: float
    status: str = "SUCCESS"
    details: Dict[str, Any] = Field(default_factory=dict)


class PipelineResult(BaseModel):
    session_id: str
    user_query_raw: str
    user_query_rewritten: str
    language: str
    intent: str
    entities: Dict[str, Any]
    decision: str  # 'answer' | 'ask_to_repeat' | 'refuse'
    reason_code: str
    answer_text: str
    audio_base64: Optional[str] = None
    sources_cited: List[str] = Field(default_factory=list)
    confidence_score: float = 1.0
    evidence_coverage: float = 1.0
    faithfulness_score: float = 1.0
    safety_note_appended: bool = False
    total_latency_ms: float = 0.0
    step_traces: List[StepTrace] = Field(default_factory=list)


class AgriculturalAssistantPipeline:
    """Orchestrates the 11-step end-to-end conversational agricultural assistant flow."""

    # Mandatory official helpline and safety notes
    KISAN_CALL_CENTRE = "1800-180-1551"
    PESTICIDE_SAFETY_NOTE_HI = (
        "\nसुरक्षा चेतावनी: किसी भी कीटनाशक दवा का उपयोग करने से पहले स्थानीय कृषि विज्ञान केंद्र (KVK) "
        "या अधिकृत कृषि अधिकारी से परामर्श अवश्य लें। लेबल निर्देशों का कड़ाई से पालन करें।"
    )
    PESTICIDE_SAFETY_NOTE_MR = (
        "\nसुरक्षा चेतावणी: कोणत्याही कीटकनाशकाचा वापर करण्यापूर्वी स्थानिक कृषी विज्ञान केंद्र (KVK) "
        "किंवा कृषी अधिकाऱ्यांचा सल्ला अवश्य घ्या. लेबलवरील सूचनांचे तंतोतंत पालन करा."
    )

    def __init__(
        self,
        asr_provider: ASRProvider,
        translator_provider: TranslatorProvider,
        retriever: HybridRetriever,
        llm_provider: LLMProvider,
        tts_provider: TTSProvider,
    ):
        self.settings = get_settings()
        self.audio_converter = AudioConverter()
        self.asr_service = ASRService(asr_provider)
        self.intent_router = IntentRouter()
        self.entity_extractor = EntityExtractor()
        self.query_rewriter = QueryRewriter()
        self.translation_service = TranslationService(translator_provider)
        self.retriever = retriever
        self.mandi_tool = MandiPriceTool()
        self.weather_tool = WeatherAdvisoryTool()
        self.generator = GroundedGenerator(llm_provider)
        self.tts_service = TTSService(tts_provider)

    def process(
        self,
        audio_bytes: Optional[bytes] = None,
        text_query: Optional[str] = None,
        language_hint: Optional[str] = "mr",
        user_phone: str = "+919999999999",
    ) -> PipelineResult:
        """Execute the 11-step conversational pipeline."""
        start_total = time.time()
        traces: List[StepTrace] = []

        # Step 1: Audio Ingestion & Format Normalization
        t0 = time.time()
        wav_audio = None
        if audio_bytes:
            wav_audio = self.audio_converter.ogg_opus_to_wav(audio_bytes)
        lat_step1 = (time.time() - t0) * 1000
        traces.append(StepTrace(step_number=1, step_name="Audio Normalization", latency_ms=round(lat_step1, 2)))

        # Step 2 & 3: VAD & ASR Transcription
        t0 = time.time()
        asr_confidence = 0.95
        if wav_audio:
            asr_res = self.asr_service.process_audio(wav_audio, language_hint=language_hint)
            raw_query = asr_res.transcript
            asr_confidence = asr_res.confidence
            detected_lang = asr_res.language
        else:
            raw_query = text_query or ""
            detected_lang = language_hint or "hi"
        lat_step23 = (time.time() - t0) * 1000
        traces.append(StepTrace(
            step_number=2, step_name="VAD & ASR Transcription", latency_ms=round(lat_step23, 2),
            details={"raw_query": raw_query, "asr_confidence": asr_confidence}
        ))

        # Check early refusal if audio is completely unintelligible
        if asr_confidence < 0.40 and len(raw_query.strip()) < 3:
            total_lat = (time.time() - start_total) * 1000
            refusal_msg = (
                f"आवाज स्पष्ट नाही आला. कृपया पुन्हा बोला किंवा किसान कॉल सेंटरच्या {self.KISAN_CALL_CENTRE} क्रमांकावर संपर्क साधा."
                if detected_lang == "mr"
                else f"आपकी आवाज स्पष्ट नहीं सुनाई दी। कृपया दोबारा बोलें या किसान कॉल सेंटर {self.KISAN_CALL_CENTRE} पर संपर्क करें।"
            )
            return PipelineResult(
                session_id=user_phone,
                user_query_raw=raw_query,
                user_query_rewritten=raw_query,
                language=detected_lang,
                intent="other",
                entities={},
                decision="ask_to_repeat",
                reason_code="LOW_ASR_CONFIDENCE",
                answer_text=refusal_msg,
                confidence_score=asr_confidence,
                total_latency_ms=round(total_lat, 2),
                step_traces=traces,
            )

        # Step 4: Text Normalization & LangID
        t0 = time.time()
        # Step 5: Code-Mixed Query Rewriting & Canonicalization
        canonical_query, detected_lang, was_rewritten = self.query_rewriter.rewrite_query(
            raw_query, default_language=detected_lang
        )
        lat_step45 = (time.time() - t0) * 1000
        traces.append(StepTrace(
            step_number=4, step_name="Language ID & Query Rewriting", latency_ms=round(lat_step45, 2),
            details={"canonical_query": canonical_query, "language": detected_lang}
        ))

        # Step 6: Intent Classification & Entity Extraction
        t0 = time.time()
        intent, intent_conf = self.intent_router.route_intent(canonical_query, language=detected_lang)
        entities = self.entity_extractor.extract_entities(canonical_query)
        lat_step6 = (time.time() - t0) * 1000
        traces.append(StepTrace(
            step_number=6, step_name="Intent & Entity Extraction", latency_ms=round(lat_step6, 2),
            details={"intent": intent, "entities": entities}
        ))

        # Step 7: Live Tool Dispatch (Mandi or Weather)
        t0 = time.time()
        is_tool_handled = False
        tool_answer = ""
        decision = "answer"
        reason_code = "SUCCESS"
        safety_note_appended = False
        evidence_docs: List[SearchResult] = []
        sources_cited: List[str] = []
        faithfulness = 1.0
        coverage = 1.0

        if intent == "market_price":
            comm = entities.get("crop") or "Cotton"
            loc = entities.get("location")
            mandi_res = self.mandi_tool.execute(commodity=comm, mandi=loc, language=detected_lang)
            tool_answer = mandi_res.get("formatted_text", "")
            sources_cited = ["Agmarknet"]
            is_tool_handled = True
        elif intent == "weather":
            loc = entities.get("location") or "Nagpur"
            weather_res = self.weather_tool.execute(location=loc, language=detected_lang)
            tool_answer = weather_res.get("formatted_text", "")
            sources_cited = ["IMD"]
            is_tool_handled = True

        lat_step7 = (time.time() - t0) * 1000
        traces.append(StepTrace(
            step_number=7, step_name="Live Tool Dispatch", latency_ms=round(lat_step7, 2),
            details={"tool_handled": is_tool_handled}
        ))

        # Step 8: Knowledge Retrieval if not a live tool
        if not is_tool_handled:
            t0 = time.time()
            crop_filter = entities.get("crop")
            filters = {"approval_status": "APPROVED"}
            if crop_filter:
                filters["crop"] = crop_filter

            evidence_docs = self.retriever.retrieve(
                query=canonical_query,
                top_k=3,
                filters=filters,
                use_query_expansion=True,
            )
            lat_step8 = (time.time() - t0) * 1000
            traces.append(StepTrace(
                step_number=8, step_name="Hybrid Retrieval & Reranking", latency_ms=round(lat_step8, 2),
                details={"candidates_found": len(evidence_docs)}
            ))

            # Step 9: Confidence Gating & Safety Refusal Check
            t0 = time.time()
            top_score = evidence_docs[0].rerank_score if evidence_docs else 0.0

            # Gating Thresholds
            if not evidence_docs or top_score < 0.35:
                decision = "refuse"
                reason_code = "LOW_EVIDENCE_SCORE"
                final_answer = (
                    f"या विषयावर आमच्या अधिकृत कृषी दस्तऐवजात पुरेशी माहिती उपलब्ध नाही. "
                    f"कृपया योग्य सल्ल्यासाठी किसान कॉल सेंटरच्या टोल-फ्री क्रमांक {self.KISAN_CALL_CENTRE} वर संपर्क साधावा."
                    if detected_lang == "mr"
                    else f"इस विषय पर हमारे अधिकृत कृषि ज्ञानकोश में पर्याप्त जानकारी उपलब्ध नहीं है। "
                    f"कृपया सही सलाह के लिए किसान कॉल सेंटर टोल-फ्री नंबर {self.KISAN_CALL_CENTRE} पर संपर्क करें।"
                )
            else:
                # Step 10: Grounded Answer Generation
                gen_res = self.generator.generate_answer(
                    query=canonical_query,
                    evidence_docs=evidence_docs,
                    language=detected_lang,
                )
                final_answer = gen_res.answer_text
                sources_cited = gen_res.sources_cited
                faithfulness = gen_res.faithfulness_score
                coverage = gen_res.evidence_coverage

                # Enforce Strict Pesticide/Dosage Rule (M10, M12, Risk RSK-1)
                is_pesticide = intent == "pest_disease" or any(
                    word in canonical_query.lower() for word in ["स्प्रे", "फवारणी", "दवा", "कीटकनाशक", "spray", "dose"]
                )
                if is_pesticide:
                    safety_note = self.PESTICIDE_SAFETY_NOTE_MR if detected_lang == "mr" else self.PESTICIDE_SAFETY_NOTE_HI
                    final_answer += safety_note
                    safety_note_appended = True

            lat_step9_10 = (time.time() - t0) * 1000
            traces.append(StepTrace(
                step_number=9, step_name="Confidence Gate & Generation", latency_ms=round(lat_step9_10, 2),
                details={"decision": decision, "reason_code": reason_code, "faithfulness": faithfulness}
            ))
        else:
            final_answer = tool_answer

        # Step 11: Text-to-Speech Synthesis
        t0 = time.time()
        tts_res = self.tts_service.synthesize_response(
            text=final_answer, language=detected_lang, include_text_copy=True
        )
        lat_step11 = (time.time() - t0) * 1000
        traces.append(StepTrace(
            step_number=11, step_name="TTS Audio Synthesis", latency_ms=round(lat_step11, 2),
            details={"duration_seconds": tts_res["duration_seconds"]}
        ))

        total_latency = (time.time() - start_total) * 1000

        return PipelineResult(
            session_id=user_phone,
            user_query_raw=raw_query,
            user_query_rewritten=canonical_query,
            language=detected_lang,
            intent=intent,
            entities=entities,
            decision=decision,
            reason_code=reason_code,
            answer_text=final_answer,
            sources_cited=sources_cited,
            confidence_score=round(asr_confidence, 4),
            evidence_coverage=round(coverage, 4),
            faithfulness_score=round(faithfulness, 4),
            safety_note_appended=safety_note_appended,
            total_latency_ms=round(total_latency, 2),
            step_traces=traces,
        )
