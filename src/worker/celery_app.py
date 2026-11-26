"""Celery application configuration and background tasks."""

from celery import Celery

from src.config import get_settings

settings = get_settings()

celery_app = Celery(
    "agri_assistant",
    broker=settings.REDIS_URL,
    backend=settings.REDIS_URL,
)

celery_app.conf.update(
    task_serializer="json",
    accept_content=["json"],
    result_serializer="json",
    timezone="Asia/Kolkata",
    enable_utc=True,
)


@celery_app.task(name="agri_assistant.health_ping")
def health_ping() -> str:
    """Lightweight worker health check task."""
    return "pong"
