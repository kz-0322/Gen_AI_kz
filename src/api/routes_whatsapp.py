"""WhatsApp Cloud API webhook routes."""

from fastapi import APIRouter, Header, HTTPException, Query, Request, Response

from src.config import get_settings
from src.modules.m1_channel.channel import ChannelLayer

router = APIRouter(prefix="/api/v1/whatsapp", tags=["WhatsApp"])
settings = get_settings()
channel_layer = ChannelLayer(
    app_secret=settings.WHATSAPP_APP_SECRET,
    verify_token=settings.WHATSAPP_VERIFY_TOKEN,
)


@router.get("/webhook")
async def verify_webhook(
    hub_mode: str = Query(None, alias="hub.mode"),
    hub_challenge: str = Query(None, alias="hub.challenge"),
    hub_verify_token: str = Query(None, alias="hub.verify_token"),
):
    """WhatsApp verification challenge endpoint."""
    challenge = channel_layer.verify_webhook_challenge(
        mode=hub_mode,
        token=hub_verify_token,
        challenge=hub_challenge,
    )
    if challenge:
        return Response(content=challenge, media_type="text/plain")
    raise HTTPException(status_code=403, detail="Verification token mismatch")


@router.post("/webhook")
async def receive_webhook(
    request: Request,
    x_hub_signature_256: str = Header(None, alias="X-Hub-Signature-256"),
):
    """Receive incoming WhatsApp messages (text & voice)."""
    payload = await request.json()
    result = channel_layer.process_incoming_payload(
        payload=payload,
        signature_header=x_hub_signature_256,
        verify_signature=bool(settings.APP_ENV == "production"),
    )
    return {"status": "success", "result": result}
