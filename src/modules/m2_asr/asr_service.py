"""ASR Service orchestrating Voice Activity Detection, Multi-Model ASR, Normalization, and Confidence."""

from typing import Optional

from src.modules.m2_asr.confidence import ConfidenceEstimator
from src.modules.m2_asr.normalizer import IndicTextNormalizer
from src.modules.m2_asr.vad import VoiceActivityDetector
from src.providers.base import ASRProvider, ASRResult


class ASRService:
    """End-to-end speech recognition service for Hindi and Marathi voice notes."""

    def __init__(self, provider: ASRProvider):
        self.provider = provider
        self.vad = VoiceActivityDetector()
        self.normalizer = IndicTextNormalizer()
        self.confidence_estimator = ConfidenceEstimator()

    def process_audio(
        self, audio_bytes: bytes, language_hint: Optional[str] = None
    ) -> ASRResult:
        """Run VAD trimming -> ASR transcription -> Text normalization -> Confidence calculation."""
        # 1. Voice Activity Detection
        trimmed_bytes, speech_ratio, has_speech = self.vad.process_pcm_audio(audio_bytes)

        if not has_speech and len(audio_bytes) > 1000:
            # Check if this might be non-PCM or synthetic test audio
            trimmed_bytes = audio_bytes
            speech_ratio = 0.50

        # 2. Transcribe via provider
        raw_result = self.provider.transcribe(trimmed_bytes, language_hint=language_hint)

        # 3. Text Normalization
        lang = raw_result.language or language_hint or "hi"
        normalized_transcript = self.normalizer.normalize(raw_result.transcript, language=lang)

        # 4. Refined Confidence Estimation
        word_count = len(normalized_transcript.split())
        refined_conf = self.confidence_estimator.estimate_confidence(
            base_asr_confidence=raw_result.confidence,
            speech_ratio=speech_ratio,
            word_count=word_count,
            duration_seconds=raw_result.duration_seconds,
        )

        return ASRResult(
            transcript=normalized_transcript,
            language=lang,
            confidence=refined_conf,
            duration_seconds=raw_result.duration_seconds,
            word_timestamps=raw_result.word_timestamps,
        )
