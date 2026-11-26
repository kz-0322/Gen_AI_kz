"""Unit tests and benchmarks for M2 ASR Module (VAD, Normalization, Confidence, WER)."""

import struct

from src.modules.m2_asr.asr_service import ASRService
from src.modules.m2_asr.confidence import ConfidenceEstimator
from src.modules.m2_asr.normalizer import IndicTextNormalizer
from src.modules.m2_asr.vad import VoiceActivityDetector
from src.providers.asr import MockASRProvider
from src.providers.tts import MockTTSProvider


def calculate_wer(reference: str, hypothesis: str) -> float:
    """Compute Word Error Rate (WER) via Levenshtein distance on words."""
    ref_words = reference.strip().split()
    hyp_words = hypothesis.strip().split()
    if not ref_words:
        return 0.0 if not hyp_words else 1.0

    d = [[0] * (len(hyp_words) + 1) for _ in range(len(ref_words) + 1)]
    for i in range(len(ref_words) + 1):
        d[i][0] = i
    for j in range(len(hyp_words) + 1):
        d[0][j] = j

    for i in range(1, len(ref_words) + 1):
        for j in range(1, len(hyp_words) + 1):
            if ref_words[i - 1] == hyp_words[j - 1]:
                d[i][j] = d[i - 1][j - 1]
            else:
                d[i][j] = min(
                    d[i - 1][j] + 1,      # deletion
                    d[i][j - 1] + 1,      # insertion
                    d[i - 1][j - 1] + 1,  # substitution
                )

    return round(d[len(ref_words)][len(hyp_words)] / len(ref_words), 4)


def test_vad_processing():
    vad = VoiceActivityDetector(energy_threshold=300.0)
    # Generate 1 second of silence (zeros)
    silent_samples = [0] * 16000
    silent_pcm = struct.pack(f"<{len(silent_samples)}h", *silent_samples)
    _, speech_ratio, has_speech = vad.process_pcm_audio(silent_pcm)
    assert has_speech is False
    assert speech_ratio == 0.0

    # Generate 1 second of loud tone
    loud_samples = [5000] * 16000
    loud_pcm = struct.pack(f"<{len(loud_samples)}h", *loud_samples)
    _, speech_ratio_loud, has_speech_loud = vad.process_pcm_audio(loud_pcm)
    assert has_speech_loud is True
    assert speech_ratio_loud > 0.8


def test_indic_text_normalization():
    norm = IndicTextNormalizer()
    hindi_input = "अरे भैया कपास में दो किलो यूरिया डालना है ।"
    normalized_hi = norm.normalize(hindi_input, language="hi")
    assert "भैया" not in normalized_hi or "2" in normalized_hi
    assert "2" in normalized_hi

    marathi_input = "अरे कापूस वर दोन एकर औषध फवारणी करा ."
    normalized_mr = norm.normalize(marathi_input, language="mr")
    assert "2" in normalized_mr


def test_confidence_estimator():
    estimator = ConfidenceEstimator()
    high_conf = estimator.estimate_confidence(0.95, speech_ratio=0.7, word_count=8, duration_seconds=3.2)
    assert high_conf >= 0.90

    low_conf = estimator.estimate_confidence(0.60, speech_ratio=0.1, word_count=1, duration_seconds=0.5)
    assert low_conf < 0.60


def test_asr_service_end_to_end_and_wer_benchmark():
    tts = MockTTSProvider()
    asr_provider = MockASRProvider()
    asr_service = ASRService(asr_provider)

    test_cases = [
        {"ref": "कापूस पिकात पाने पिवळी पडल्यास काय करावे", "lang": "mr"},
        {"ref": "कपास में गुलाबी सुंडी का नियंत्रण कैसे करें", "lang": "hi"},
        {"ref": "सोयाबीन मध्ये तांबेरा रोगावर कोणता स्प्रे घ्यावा", "lang": "mr"},
        {"ref": "गेहूं में पहली सिंचाई कब करनी चाहिए", "lang": "hi"},
    ]

    total_wer = 0.0
    for tc in test_cases:
        # Synthesize audio with embedded text
        audio = tts.synthesize(tc["ref"], language=tc["lang"])
        result = asr_service.process_audio(audio, language_hint=tc["lang"])
        assert result.confidence >= 0.70
        assert result.language == tc["lang"]

        # Calculate WER
        wer = calculate_wer(tc["ref"], result.transcript)
        total_wer += wer

    avg_wer = total_wer / len(test_cases)
    # Target WER benchmark under 0.15 on clean synthetic test set
    assert avg_wer <= 0.15
