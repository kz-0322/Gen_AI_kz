"""Unit tests for M11 TTS Delivery Module."""

from src.modules.m11_tts.tts_service import TTSService
from src.providers.tts import MockTTSProvider


def test_tts_service_synthesis_and_duration():
    provider = MockTTSProvider()
    service = TTSService(provider)

    marathi_text = "कापूस पिकामध्ये पाने पिवळी पडल्यास मॅग्नेशियम सल्फेट १० ग्रॅम प्रति लिटर पाण्यात मिसळून फवारावे."
    result = service.synthesize_response(marathi_text, language="mr", include_text_copy=True)

    assert result["format"] == "wav"
    assert len(result["audio_bytes"]) > 1000
    # Check valid RIFF/WAVE header
    assert result["audio_bytes"][:4] == b"RIFF"
    assert result["audio_bytes"][8:12] == b"WAVE"
    # Ensure audio duration is under 30 seconds
    assert result["duration_seconds"] <= 30.0
    assert result["text_copy"] == marathi_text
    assert result["language"] == "mr"


def test_tts_service_long_text_truncation_under_30s():
    provider = MockTTSProvider()
    service = TTSService(provider)

    long_text = " ".join(["कृषि सल्ला"] * 120)
    result = service.synthesize_response(long_text, language="hi")
    assert result["duration_seconds"] <= 30.0
