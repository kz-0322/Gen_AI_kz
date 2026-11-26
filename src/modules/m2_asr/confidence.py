"""Per-utterance confidence score estimator combining acoustic scores and audio quality."""



class ConfidenceEstimator:
    """Calculates comprehensive utterance confidence score."""

    @staticmethod
    def estimate_confidence(
        base_asr_confidence: float,
        speech_ratio: float,
        word_count: int,
        duration_seconds: float,
    ) -> float:
        """Combine raw ASR probability with audio metrics into a robust confidence score."""
        score = base_asr_confidence

        # Penalize if utterance is extremely short with low speech ratio
        if duration_seconds < 0.8 and word_count <= 1:
            score *= 0.70

        # Penalize if speech ratio indicates high background noise/silence
        if speech_ratio < 0.20:
            score *= 0.85
        elif speech_ratio > 0.40:
            score = min(1.0, score * 1.05)

        # Penalize if empty or only 1 word
        if word_count == 0:
            return 0.0

        return round(min(1.0, max(0.05, score)), 4)
