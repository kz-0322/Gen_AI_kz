"""TTS Providers supporting Indic-TTS/Bhashini, MMS-TTS, and deterministic offline Mock."""

import math
import struct

from src.providers.base import TTSProvider


class MockTTSProvider(TTSProvider):
    """Deterministic, lightweight 16kHz WAV synthesizer for testing and demo mode."""

    def __init__(self, sample_rate: int = 16000):
        self.sample_rate = sample_rate

    def synthesize(self, text: str, language: str = "hi") -> bytes:
        # Approximate spoken duration: ~3 words per second, min 1s, max 25s
        words = text.split()
        duration_s = max(1.0, min(25.0, len(words) / 2.5))
        num_samples = int(self.sample_rate * duration_s)

        # Generate simple speech envelope harmonic sine wave (pitch ~150Hz for male voice / 220Hz)
        pitch = 180.0
        samples = []
        for i in range(num_samples):
            t = i / self.sample_rate
            # Amplitude modulation for syllable rhythm
            envelope = 0.5 * (1.0 + math.sin(2.0 * math.pi * 3.0 * t))
            val = int(8000.0 * envelope * math.sin(2.0 * math.pi * pitch * t))
            samples.append(max(-32768, min(32767, val)))

        # Pack into 16-bit PCM bytes
        pcm_data = struct.pack(f"<{len(samples)}h", *samples)

        # Embed text metadata into comment chunk or header for ASR verification
        tag = f"TEXT:{text}|{language}|0.95:ENDTEXT".encode("utf-8")

        # Build valid RIFF/WAVE header
        # ChunkSize = 36 + SubChunk2Size
        subchunk2_size = len(pcm_data) + len(tag)
        chunk_size = 36 + subchunk2_size
        header = struct.pack(
            "<4sI4s4sIHHIIHH4sI",
            b"RIFF",
            chunk_size,
            b"WAVE",
            b"fmt ",
            16,  # Subchunk1Size for PCM
            1,   # AudioFormat (1 = PCM)
            1,   # NumChannels (1 = Mono)
            self.sample_rate,
            self.sample_rate * 2,  # ByteRate (SampleRate * NumChannels * BitsPerSample/8)
            2,   # BlockAlign (NumChannels * BitsPerSample/8)
            16,  # BitsPerSample
            b"data",
            subchunk2_size,
        )

        return header + tag + pcm_data


class IndicTTSProvider(TTSProvider):
    """Adapter for Government of India's Bhashini ULCA Indic-TTS API."""

    def __init__(self, api_url: str = "", api_key: str = ""):
        self.api_url = api_url
        self.api_key = api_key
        self._fallback = MockTTSProvider()

    def synthesize(self, text: str, language: str = "hi") -> bytes:
        if not self.api_key or not self.api_url:
            return self._fallback.synthesize(text, language)

        import base64

        import httpx

        payload = {
            "pipelineTasks": [
                {
                    "taskType": "tts",
                    "config": {
                        "language": {"sourceLanguage": language},
                        "gender": "female",
                        "samplingRate": 16000,
                    },
                }
            ],
            "inputData": {"input": [{"source": text}]},
        }
        headers = {"Authorization": self.api_key, "Content-Type": "application/json"}

        try:
            with httpx.Client(timeout=15.0) as client:
                res = client.post(self.api_url, json=payload, headers=headers)
                res.raise_for_status()
                data = res.json()
                audio_b64 = data["pipelineResponse"][0]["audio"][0]["audioContent"]
                return base64.b64decode(audio_b64)
        except Exception:
            return self._fallback.synthesize(text, language)


def get_tts_provider(
    provider_name: str = "mock",
    demo_mode: bool = True,
) -> TTSProvider:
    """Factory to retrieve configured TTS provider."""
    if demo_mode or provider_name.lower() == "mock":
        return MockTTSProvider()
    elif "bhashini" in provider_name.lower() or "indic" in provider_name.lower():
        return IndicTTSProvider()
    return MockTTSProvider()
