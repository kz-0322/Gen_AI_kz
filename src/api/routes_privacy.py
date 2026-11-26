"""Privacy and DPDP Act compliance REST API routes."""

import time
from typing import Any, Dict, List

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel

from src.modules.m1_channel.session_store import SessionStore

router = APIRouter(prefix="/api/v1/privacy", tags=["Privacy & Compliance"])
session_store = SessionStore()
compliance_audit_log: List[Dict[str, Any]] = []


class ConsentPayload(BaseModel):
    phone_number: str
    consent_granted: bool
    purpose: str = "Agricultural Advisory and Voice Note Processing"


@router.post("/consent")
async def record_consent(payload: ConsentPayload):
    """Record explicit farmer data consent under DPDP Act 2023."""
    session_store.get_or_create_session(payload.phone_number)
    session_store.update_consent(payload.phone_number, payload.consent_granted)
    audit_entry = {
        "event": "CONSENT_UPDATED",
        "phone_hash": SessionStore.hash_phone(payload.phone_number),
        "consent_granted": payload.consent_granted,
        "purpose": payload.purpose,
        "timestamp": time.time(),
    }
    compliance_audit_log.append(audit_entry)
    return {"status": "SUCCESS", "audit_entry": audit_entry}


@router.delete("/user/{phone_hash}")
async def delete_user_data(phone_hash: str):
    """Right to Erasure (DPDP Act): permanently delete farmer session and history."""
    # Find session
    if phone_hash in session_store._sessions:
        del session_store._sessions[phone_hash]
        audit_entry = {
            "event": "USER_DATA_DELETED",
            "phone_hash": phone_hash,
            "timestamp": time.time(),
        }
        compliance_audit_log.append(audit_entry)
        return {"status": "DELETED", "phone_hash": phone_hash}
    raise HTTPException(status_code=404, detail="User record not found or already erased")


@router.get("/audit-log")
async def get_audit_log():
    """Retrieve compliance audit trail."""
    return {
        "total_records": len(compliance_audit_log),
        "audit_trail": compliance_audit_log[-50:],
    }
