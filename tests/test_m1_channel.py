"""Unit tests for M1 Channel Layer (Webhook, Dedupe, Conversion, Session)."""

import hashlib
import hmac

from src.modules.m1_channel.audio_converter import AudioConverter
from src.modules.m1_channel.session_store import SessionStore
from src.modules.m1_channel.webhook_verifier import MessageDeduplicator, WebhookVerifier


def test_webhook_signature_verification():
    app_secret = "test_app_secret_123"
    verifier = WebhookVerifier(app_secret=app_secret)
    payload = b'{"object": "whatsapp_business_account"}'

    # Generate valid signature
    valid_sig = "sha256=" + hmac.new(app_secret.encode("utf-8"), payload, hashlib.sha256).hexdigest()
    assert verifier.verify_signature(payload, valid_sig) is True

    # Invalid signature
    assert verifier.verify_signature(payload, "sha256=invalidhash123") is False


def test_message_deduplicator():
    dedup = MessageDeduplicator(ttl_seconds=60)
    msg_id = "wamid.HBgLMTAwMDAwMDAw"

    assert dedup.is_duplicate(msg_id) is False  # First time: not duplicate
    assert dedup.is_duplicate(msg_id) is True   # Second time: duplicate!


def test_audio_converter_wav_output():
    conv = AudioConverter()
    # Provide synthetic Opus/raw bytes
    sample_bytes = b"TEXT:Test audio data for conversion:ENDTEXT"
    wav = conv.ogg_opus_to_wav(sample_bytes)
    assert len(wav) >= 44
    assert wav[:4] == b"RIFF"
    assert wav[8:12] == b"WAVE"


def test_session_store_dpdp_consent_and_deletion():
    store = SessionStore()
    phone = "+919876543210"

    session = store.get_or_create_session(phone, default_language="mr")
    assert session["language"] == "mr"
    assert session["consent_granted"] is True
    assert "XXXXX" in session["phone_number_masked"]

    # Test update consent
    store.update_consent(phone, False)
    assert store.get_or_create_session(phone)["consent_granted"] is False

    # Test DPDP right to erasure (deletion)
    deleted = store.delete_session(phone)
    assert deleted is True
    # Next get creates fresh session
    assert store.get_or_create_session(phone)["interaction_count"] == 1
