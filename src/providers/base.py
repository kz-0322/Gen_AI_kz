"""Base provider interfaces for swappable ML and service components."""

from abc import ABC, abstractmethod
from typing import Any, Dict, List, Optional

from pydantic import BaseModel, Field


class ASRResult(BaseModel):
    """Result of Automatic Speech Recognition."""
    transcript: str
    language: str  # 'hi', 'mr', 'en'
    confidence: float = Field(ge=0.0, le=1.0)
    duration_seconds: float = 0.0
    word_timestamps: List[Dict[str, Any]] = Field(default_factory=list)


class TranslationResult(BaseModel):
    """Result of Machine Translation."""
    translated_text: str
    source_language: str
    target_language: str
    glossary_terms_applied: List[str] = Field(default_factory=list)


class ChunkMetadata(BaseModel):
    """Metadata schema for ingested knowledge chunks."""
    chunk_id: str
    doc_id: str
    title: str
    source: str
    publisher: str
    crop: Optional[str] = None
    state: Optional[str] = None
    season: Optional[str] = None
    language: str = "hi"
    date: str
    version: str = "v1"
    license: str
    approval_status: str = "APPROVED"  # APPROVED | PENDING_REVIEW | REJECTED


class SearchResult(BaseModel):
    """Retrieved document chunk with retrieval scores."""
    chunk_id: str
    doc_id: str
    title: str
    content: str
    metadata: ChunkMetadata
    dense_score: float = 0.0
    bm25_score: float = 0.0
    rrf_score: float = 0.0
    rerank_score: float = 0.0


class GenerationResult(BaseModel):
    """Output of grounded answer generation."""
    answer_text: str
    language: str
    sources_cited: List[str] = Field(default_factory=list)
    missing_information: Optional[str] = None
    evidence_coverage: float = Field(ge=0.0, le=1.0, default=1.0)
    faithfulness_score: float = Field(ge=0.0, le=1.0, default=1.0)
    is_grounded: bool = True


# --- Abstract Provider Interfaces ---

class ASRProvider(ABC):
    """Interface for Automatic Speech Recognition."""

    @abstractmethod
    def transcribe(self, audio_bytes: bytes, language_hint: Optional[str] = None) -> ASRResult:
        """Transcribe raw audio bytes to text with confidence and language ID."""
        pass


class TranslatorProvider(ABC):
    """Interface for Multilingual Machine Translation."""

    @abstractmethod
    def translate(
        self,
        text: str,
        source_lang: str,
        target_lang: str,
        glossary: Optional[Dict[str, str]] = None,
    ) -> TranslationResult:
        """Translate text with optional domain glossary enforcement."""
        pass


class EmbedderProvider(ABC):
    """Interface for Text Embedding Models."""

    @abstractmethod
    def embed_texts(self, texts: List[str]) -> List[List[float]]:
        """Compute dense vector embeddings for a batch of texts."""
        pass

    @abstractmethod
    def embed_query(self, query: str) -> List[float]:
        """Compute dense vector embedding for a single query."""
        pass

    @property
    @abstractmethod
    def dimension(self) -> int:
        """Dimension of the embedding vector."""
        pass


class RerankerProvider(ABC):
    """Interface for Cross-Encoder Rerankers."""

    @abstractmethod
    def rerank(self, query: str, documents: List[str]) -> List[float]:
        """Compute cross-encoder relevance scores for query-document pairs."""
        pass


class LLMProvider(ABC):
    """Interface for Large Language Models."""

    @abstractmethod
    def generate(
        self,
        prompt: str,
        system_prompt: Optional[str] = None,
        temperature: float = 0.1,
        max_tokens: int = 512,
    ) -> str:
        """Generate response text given prompt and system instructions."""
        pass


class TTSProvider(ABC):
    """Interface for Text-to-Speech Synthesis."""

    @abstractmethod
    def synthesize(self, text: str, language: str) -> bytes:
        """Synthesize spoken audio bytes (WAV/MP3/OGG) for given text and language."""
        pass


class MandiTool(ABC):
    """Interface for Mandi / APMC Market Price Tools."""

    @abstractmethod
    def get_prices(
        self, commodity: str, state: Optional[str] = None, mandi: Optional[str] = None
    ) -> Dict[str, Any]:
        """Fetch market prices with timestamp and caching."""
        pass


class WeatherTool(ABC):
    """Interface for Weather Advisory Tools."""

    @abstractmethod
    def get_weather(self, location: str, state: Optional[str] = None) -> Dict[str, Any]:
        """Fetch weather forecasts and advisories with timestamp and caching."""
        pass
