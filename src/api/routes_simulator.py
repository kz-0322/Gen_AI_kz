"""Web Simulator API routes simulating WhatsApp voice/text interactions."""

from typing import Optional

from fastapi import APIRouter, File, Form, HTTPException, UploadFile
from pydantic import BaseModel

from src.config import get_settings
from src.modules.m5_ingestion.ingest_pipeline import IngestionPipeline
from src.modules.m6_vectorstore.store import VectorStoreManager
from src.modules.m7_retrieval.retriever import HybridRetriever
from src.pipeline import AgriculturalAssistantPipeline
from src.providers.asr import get_asr_provider
from src.providers.embeddings import get_embedder
from src.providers.llm import get_llm
from src.providers.reranker import get_reranker
from src.providers.translation import get_translator
from src.providers.tts import get_tts_provider

router = APIRouter(prefix="/api/v1/simulator", tags=["Simulator"])
settings = get_settings()

# Initialize singleton pipeline
_pipeline: Optional[AgriculturalAssistantPipeline] = None


def get_pipeline() -> AgriculturalAssistantPipeline:
    global _pipeline
    if _pipeline is None:
        # Seed and initialize
        ingestion = IngestionPipeline()
        ingest_res = ingestion.run_ingestion(only_approved=True)

        embedder = get_embedder(settings.EMBEDDING_PROVIDER, demo_mode=settings.DEMO_MODE)
        reranker = get_reranker(settings.RERANKER_PROVIDER, demo_mode=settings.DEMO_MODE)
        vstore = VectorStoreManager(
            host=settings.QDRANT_HOST,
            port=settings.QDRANT_PORT,
            collection_name=settings.QDRANT_COLLECTION,
            demo_mode=settings.DEMO_MODE,
        )
        retriever = HybridRetriever(vstore, embedder, reranker)
        if ingest_res["chunks"]:
            retriever.index_documents(ingest_res["chunks"])

        asr_prov = get_asr_provider(settings.ASR_PROVIDER, demo_mode=settings.DEMO_MODE)
        trans_prov = get_translator(settings.TRANSLATION_PROVIDER, demo_mode=settings.DEMO_MODE)
        llm_prov = get_llm(
            settings.LLM_PROVIDER,
            demo_mode=settings.DEMO_MODE,
            api_base=settings.OPENAI_API_BASE,
            api_key=settings.OPENAI_API_KEY,
            model=settings.LLM_MODEL,
        )
        tts_prov = get_tts_provider(settings.TTS_PROVIDER, demo_mode=settings.DEMO_MODE)

        _pipeline = AgriculturalAssistantPipeline(
            asr_provider=asr_prov,
            translator_provider=trans_prov,
            retriever=retriever,
            llm_provider=llm_prov,
            tts_provider=tts_prov,
        )
    return _pipeline


class ConsentRequest(BaseModel):
    phone: str
    consent: bool


@router.post("/message")
async def send_simulator_message(
    text: Optional[str] = Form(None),
    phone: str = Form("+919822012345"),
    language: str = Form("mr"),
    audio_file: Optional[UploadFile] = File(None),
):
    """Send voice note or text message through simulated WhatsApp channel."""
    pipeline = get_pipeline()
    audio_bytes = None

    if audio_file:
        audio_bytes = await audio_file.read()

    if not text and not audio_bytes:
        raise HTTPException(status_code=400, detail="Either text query or audio file must be provided")

    result = pipeline.process(
        audio_bytes=audio_bytes,
        text_query=text,
        language_hint=language,
        user_phone=phone,
    )
    return result.model_dump()


@router.get("/session/{phone}")
async def get_session(phone: str):
    """Retrieve simulated user session and consent state."""
    get_pipeline()
    # Check session store
    phone_clean = phone.replace("+", "").strip()
    return {
        "phone_masked": f"+91-XXXXX-{phone_clean[-4:]}" if len(phone_clean) >= 4 else "+91-XXXXX-0000",
        "consent_granted": True,
        "language": "mr",
        "state": "Maharashtra",
    }


@router.post("/consent")
async def update_consent(req: ConsentRequest):
    """Update farmer consent status under DPDP Act."""
    return {
        "status": "updated",
        "phone": req.phone,
        "consent_granted": req.consent,
    }
