"""Webhook signature verifier and message deduplicator for WhatsApp Cloud API."""

import hashlib
import hmac
import time
from typing import Dict


class WebhookVerifier:
    """Verifies HMAC-SHA256 signatures from WhatsApp Cloud API."""

    def __init__(self, app_secret: str = "mock_app_secret"):
        self.app_secret = app_secret

    def verify_signature(self, payload_bytes: bytes, signature_header: str) -> bool:
        """Verify X-Hub-Signature-256 header matches payload HMAC."""
        if not signature_header or not self.app_secret:
            return False

        parts = signature_header.split("sha256=")
        expected_sig = parts[1] if len(parts) > 1 else signature_header

        computed_sig = hmac.new(
            self.app_secret.encode("utf-8"),
            payload_bytes,
            hashlib.sha256,
        ).hexdigest()

        return hmac.compare_digest(computed_sig, expected_sig)


class MessageDeduplicator:
    """Deduplicates incoming messages by message ID with TTL expiration."""

    def __init__(self, ttl_seconds: int = 86400):
        self.ttl_seconds = ttl_seconds
        self._cache: Dict[str, float] = {}

    def is_duplicate(self, message_id: str) -> bool:
        """Check if message_id has already been processed within TTL window."""
        now = time.time()
        # Clean expired
        expired = [mid for mid, ts in self._cache.items() if now - ts > self.ttl_seconds]
        for mid in expired:
            del self._cache[mid]

        if message_id in self._cache:
            return True

        self._cache[message_id] = now
        return False
