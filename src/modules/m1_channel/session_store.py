"""Session and DPDP consent store for farmer interactions."""

import hashlib
import time
from typing import Any, Dict, Optional


class SessionStore:
    """Stores farmer conversation state, preferred language, region, and DPDP consent."""

    def __init__(self):
        self._sessions: Dict[str, Dict[str, Any]] = {}

    @staticmethod
    def hash_phone(phone_number: str) -> str:
        """Hash phone number using SHA-256 for privacy-preserving storage."""
        cleaned = phone_number.replace("+", "").replace("-", "").strip()
        return hashlib.sha256(cleaned.encode("utf-8")).hexdigest()

    def get_or_create_session(
        self,
        phone_number: str,
        default_language: str = "hi",
        state: Optional[str] = "Maharashtra",
    ) -> Dict[str, Any]:
        """Get existing session or initialize a new one with default consent state."""
        phone_hash = self.hash_phone(phone_number)
        now = time.time()

        if phone_hash not in self._sessions:
            self._sessions[phone_hash] = {
                "phone_hash": phone_hash,
                "phone_number_masked": f"+91-XXXXX-{phone_number[-4:]}" if len(phone_number) >= 4 else "+91-XXXXX-0000",
                "language": default_language,
                "state": state,
                "consent_granted": True,  # Implicit for demo or explicit
                "consent_timestamp": now,
                "created_at": now,
                "last_active": now,
                "interaction_count": 0,
            }

        session = self._sessions[phone_hash]
        session["last_active"] = now
        session["interaction_count"] += 1
        return session

    def update_language(self, phone_number: str, language: str):
        """Update farmer's preferred language."""
        phone_hash = self.hash_phone(phone_number)
        if phone_hash in self._sessions:
            self._sessions[phone_hash]["language"] = language

    def update_consent(self, phone_number: str, consent: bool):
        """Record explicit consent update under DPDP Act."""
        phone_hash = self.hash_phone(phone_number)
        if phone_hash in self._sessions:
            self._sessions[phone_hash]["consent_granted"] = consent
            self._sessions[phone_hash]["consent_timestamp"] = time.time()

    def delete_session(self, phone_number: str) -> bool:
        """Right to erasure (DPDP Act): permanently delete farmer session and history."""
        phone_hash = self.hash_phone(phone_number)
        if phone_hash in self._sessions:
            del self._sessions[phone_hash]
            return True
        return False
