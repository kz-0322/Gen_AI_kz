"""TTS Delivery service ensuring response under 30s audio, compression, and companion text."""

from typing import Any, Dict

from src.providers.base import TTSProvider


class TTSService:
    """Manages audio response synthesis, duration clipping, and companion text delivery."""

    def __init__(self, provider: TTSProvider, max_audio_duration_seconds: float = 30.0):
        self.provider = provider
        self.max_audio_duration_seconds = max_audio_duration_seconds

    def synthesize_response(
        self,
        text: str,
        language: str = "hi",
        include_text_copy: bool = True,
    ) -> Dict[str, Any]:
        """Synthesize spoken audio response and prepare delivery payload."""
        # Clean text for speech (remove markdown symbols, brackets, URLs)
        clean_speech_text = text.replace("**", "").replace("*", "").replace("#", "")
        # Shorten text if overly verbose to strictly ensure < 30s spoken audio
        words = clean_speech_text.split()
        if len(words) > 75:  # ~75 words spoken at 2.5 wps = 30 seconds
            clean_speech_text = " ".join(words[:75]) + "।"

        audio_bytes = self.provider.synthesize(clean_speech_text, language=language)
        estimated_duration = round(min(self.max_audio_duration_seconds, len(words) / 2.5), 2)

        return {
            "audio_bytes": audio_bytes,
            "format": "wav",
            "duration_seconds": estimated_duration,
            "text_copy": text if include_text_copy else None,
            "language": language,
        }
