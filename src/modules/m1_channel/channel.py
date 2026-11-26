"""Channel layer dispatcher handling WhatsApp webhook lifecycle and audio conversion."""

from typing import Any, Dict, Optional

from src.modules.m1_channel.audio_converter import AudioConverter
from src.modules.m1_channel.session_store import SessionStore
from src.modules.m1_channel.webhook_verifier import MessageDeduplicator, WebhookVerifier


class ChannelLayer:
    """Coordinates channel security, audio conversion, deduplication, and session tracking."""

    def __init__(
        self,
        app_secret: str = "mock_app_secret",
        verify_token: str = "agri_assistant_verify_token_secure",
    ):
        self.verify_token = verify_token
        self.verifier = WebhookVerifier(app_secret=app_secret)
        self.deduplicator = MessageDeduplicator()
        self.audio_converter = AudioConverter()
        self.session_store = SessionStore()

    def verify_webhook_challenge(
        self, mode: Optional[str], token: Optional[str], challenge: Optional[str]
    ) -> Optional[str]:
        """Process GET verification challenge from Meta WhatsApp Webhook."""
        if mode == "subscribe" and token == self.verify_token:
            return challenge
        return None

    def process_incoming_payload(
        self,
        payload: Dict[str, Any],
        signature_header: Optional[str] = None,
        verify_signature: bool = False,
    ) -> Dict[str, Any]:
        """Parse incoming WhatsApp webhook payload into normalized channel event."""
        # Signature verification if requested
        if verify_signature and signature_header:
            import json
            raw_body = json.dumps(payload).encode("utf-8")
            if not self.verifier.verify_signature(raw_body, signature_header):
                return {"status": "REJECTED_INVALID_SIGNATURE"}

        entry = payload.get("entry", [{}])[0]
        changes = entry.get("changes", [{}])[0]
        value = changes.get("value", {})
        messages = value.get("messages", [])

        if not messages:
            return {"status": "NO_MESSAGES"}

        msg = messages[0]
        message_id = msg.get("id", "msg-unknown")

        # Deduplication check
        if self.deduplicator.is_duplicate(message_id):
            return {
                "status": "DUPLICATE_IGNORED",
                "message_id": message_id,
            }

        sender_phone = msg.get("from", "+919999999999")
        msg_type = msg.get("type", "text")

        # Retrieve or initialize session
        session = self.session_store.get_or_create_session(sender_phone)

        extracted_text = None
        raw_audio_bytes = None

        if msg_type == "text":
            extracted_text = msg.get("text", {}).get("body", "")
        elif msg_type in ("audio", "voice"):
            audio_info = msg.get("audio", {}) or msg.get("voice", {})
            # In live production, download audio using audio_id via WhatsApp Graph API
            # For testing/demo mode, audio payload is embedded or fetched
            extracted_text = audio_info.get("simulated_text", None)

        return {
            "status": "PROCESSED",
            "message_id": message_id,
            "sender_phone": sender_phone,
            "phone_hash": session["phone_hash"],
            "language": session["language"],
            "state": session["state"],
            "type": msg_type,
            "text": extracted_text,
            "audio_bytes": raw_audio_bytes,
        }
