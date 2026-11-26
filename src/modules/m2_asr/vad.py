"""Voice Activity Detection (VAD) and audio frame energy processing."""

import struct
from typing import List, Tuple


class VoiceActivityDetector:
    """Detects speech vs silence in 16kHz 16-bit mono PCM WAV audio."""

    def __init__(self, energy_threshold: float = 300.0, frame_duration_ms: int = 30):
        self.energy_threshold = energy_threshold
        self.frame_duration_ms = frame_duration_ms
        self.sample_rate = 16000
        self.frame_size = int(self.sample_rate * (self.frame_duration_ms / 1000.0))  # 480 samples

    def calculate_frame_energy(self, pcm_samples: List[int]) -> float:
        """Compute root-mean-square (RMS) energy of PCM audio samples."""
        if not pcm_samples:
            return 0.0
        sum_sq = sum(s * s for s in pcm_samples)
        return (sum_sq / len(pcm_samples)) ** 0.5

    def process_pcm_audio(self, raw_bytes: bytes) -> Tuple[bytes, float, bool]:
        """Strip silence and determine if audio contains valid speech.

        Returns:
            (trimmed_bytes, speech_ratio, has_speech)
        """
        # Strip WAV header (usually 44 bytes) if present
        header = b""
        payload = raw_bytes
        if len(raw_bytes) > 44 and raw_bytes[:4] == b"RIFF" and raw_bytes[8:12] == b"WAVE":
            header = raw_bytes[:44]
            payload = raw_bytes[44:]

        num_samples = len(payload) // 2
        if num_samples == 0:
            return raw_bytes, 0.0, False

        try:
            samples = struct.unpack(f"<{num_samples}h", payload[: num_samples * 2])
        except Exception:
            return raw_bytes, 1.0, True

        frames = []
        speech_frames = []
        for i in range(0, len(samples), self.frame_size):
            frame = samples[i : i + self.frame_size]
            if len(frame) == self.frame_size:
                energy = self.calculate_frame_energy(frame)
                is_speech = energy >= self.energy_threshold
                frames.append((frame, is_speech))
                if is_speech:
                    speech_frames.append(frame)

        if not frames:
            return raw_bytes, 0.0, False

        speech_ratio = len(speech_frames) / len(frames)
        has_speech = speech_ratio >= 0.10 and len(speech_frames) >= 3

        # If speech exists, pack trimmed speech frames back
        if has_speech:
            trimmed_samples = []
            for frame in speech_frames:
                trimmed_samples.extend(frame)
            trimmed_payload = struct.pack(f"<{len(trimmed_samples)}h", *trimmed_samples)
            final_bytes = header + trimmed_payload if header else trimmed_payload
            return final_bytes, round(speech_ratio, 4), True

        return raw_bytes, round(speech_ratio, 4), False
