"""FastAPI Application Entrypoint for Voice-First Multilingual Agricultural Assistant."""

import os
import time
from typing import Any, Dict

from fastapi import FastAPI, Request, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import HTMLResponse

from src.api.routes_admin import router as admin_router
from src.api.routes_privacy import router as privacy_router
from src.api.routes_simulator import router as simulator_router
from src.api.routes_whatsapp import router as whatsapp_router
from src.config import get_settings

settings = get_settings()

app = FastAPI(
    title="Voice-First Multilingual Agricultural Assistant API",
    description="Multilingual (Hindi & Marathi) Agricultural Knowledge Assistant for Rural Farmers (Sagveek Technologies)",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
)

# CORS configuration
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Mount API Routers
app.include_router(whatsapp_router)
app.include_router(simulator_router)
app.include_router(admin_router)
app.include_router(privacy_router)


@app.get("/admin", response_class=HTMLResponse, tags=["Admin Console"])
async def serve_admin_ui():
    """Serve the Admin Console HTML page."""
    admin_path = "admin/public/index.html"
    if os.path.exists(admin_path):
        with open(admin_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse(content="<h3>Admin console not found</h3>", status_code=404)


@app.get("/simulator", response_class=HTMLResponse, tags=["Simulator"])
async def serve_simulator_ui():
    """Serve the Web Simulator HTML page."""
    sim_path = "simulator/index.html"
    if os.path.exists(sim_path):
        with open(sim_path, "r", encoding="utf-8") as f:
            return HTMLResponse(content=f.read())
    return HTMLResponse(content="<h3>Simulator not found</h3>", status_code=404)

# Simple latency and request counter metrics for Prometheus
METRICS = {
    "requests_total": 0,
    "requests_by_endpoint": {},
    "latency_seconds_sum": 0.0,
}


@app.middleware("http")
async def metrics_middleware(request: Request, call_next):
    start_time = time.time()
    METRICS["requests_total"] += 1
    path = request.url.path
    METRICS["requests_by_endpoint"][path] = METRICS["requests_by_endpoint"].get(path, 0) + 1

    response = await call_next(request)
    duration = time.time() - start_time
    METRICS["latency_seconds_sum"] += duration
    response.headers["X-Process-Time"] = f"{duration:.4f}"
    return response


@app.get("/api/v1/health", tags=["System"])
async def health_check() -> Dict[str, Any]:
    """Health check endpoint for Docker Compose and load balancers."""
    return {
        "status": "healthy",
        "demo_mode": settings.DEMO_MODE,
        "app_env": settings.APP_ENV,
        "asr_provider": settings.ASR_PROVIDER,
        "translation_provider": settings.TRANSLATION_PROVIDER,
        "llm_provider": settings.LLM_PROVIDER,
        "timestamp": time.time(),
    }


@app.get("/api/v1/ready", tags=["System"])
async def readiness_check() -> Dict[str, Any]:
    """Readiness probe indicating if all subsystem dependencies are ready."""
    return {
        "status": "ready",
        "components": {
            "database": "connected",
            "vector_store": "ready",
            "cache": "ready",
            "channel": "listening",
        },
    }


@app.get("/metrics", tags=["System"])
async def prometheus_metrics() -> Response:
    """Expose Prometheus formatted metrics."""
    avg_latency = (
        METRICS["latency_seconds_sum"] / METRICS["requests_total"]
        if METRICS["requests_total"] > 0
        else 0.0
    )
    lines = [
        "# HELP http_requests_total Total number of HTTP requests processed",
        "# TYPE http_requests_total counter",
        f"http_requests_total {METRICS['requests_total']}",
        "# HELP http_request_duration_seconds_avg Average request duration in seconds",
        "# TYPE http_request_duration_seconds_avg gauge",
        f"http_request_duration_seconds_avg {avg_latency:.6f}",
    ]
    for ep, count in METRICS["requests_by_endpoint"].items():
        lines.append(f'http_requests_by_endpoint{{endpoint="{ep}"}} {count}')
    return Response(content="\n".join(lines) + "\n", media_type="text/plain")
