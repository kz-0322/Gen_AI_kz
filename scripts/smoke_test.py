"""Automated End-to-End Smoke Test for the Voice-First Multilingual Agricultural Assistant.

Verifies system health, Marathi cotton query, mandi price tool, weather advisory tool,
safety refusal with Kisan Call Centre referral, and UI/privacy endpoints.
"""

import sys
from pathlib import Path

# Ensure project root is on sys.path when invoked directly
ROOT_DIR = Path(__file__).resolve().parent.parent
if str(ROOT_DIR) not in sys.path:
    sys.path.insert(0, str(ROOT_DIR))

from fastapi.testclient import TestClient  # noqa: E402

from src.api.main import app  # noqa: E402
from src.api.routes_simulator import get_pipeline  # noqa: E402


def run_smoke_tests() -> None:
    client = TestClient(app)

    # 1. System Health, Readiness, and Metrics
    health_resp = client.get("/api/v1/health")
    assert health_resp.status_code == 200, f"Health check failed: {health_resp.text}"
    assert health_resp.json()["status"] == "healthy"

    ready_resp = client.get("/api/v1/ready")
    assert ready_resp.status_code == 200, f"Readiness check failed: {ready_resp.text}"
    assert ready_resp.json()["status"] == "ready"

    metrics_resp = client.get("/metrics")
    assert metrics_resp.status_code == 200
    assert "http_requests_total" in metrics_resp.text

    # 2. UI & Privacy Endpoints
    assert client.get("/simulator").status_code == 200
    assert client.get("/admin").status_code == 200
    assert client.get("/api/v1/privacy/audit-log").status_code == 200

    # 3. Pipeline End-to-End Checks
    pipeline = get_pipeline()

    # 3a. Marathi Cotton Yellow Leaves Query
    cotton_res = pipeline.process(
        text_query="कापूस पिकात पाने पिवळी का पडतात आणि काय उपाय करावा?",
        language_hint="mr",
        user_phone="+919822012345",
    )
    assert cotton_res.decision == "answer", f"Unexpected cotton decision: {cotton_res.decision}"
    assert len(cotton_res.sources_cited) >= 1, "Expected at least 1 source citation"

    # 3b. Mandi Price Query (Akola Cotton)
    mandi_res = pipeline.process(
        text_query="अकोला मार्केट मध्ये कापूस चा काय भाव आहे?",
        language_hint="mr",
        user_phone="+919822012345",
    )
    assert mandi_res.decision == "answer"
    assert mandi_res.intent == "market_price"
    assert "Agmarknet" in mandi_res.answer_text

    # 3c. Weather Advisory Query (Nagpur)
    weather_res = pipeline.process(
        text_query="नागपूर में मौसम कैसा रहेगा क्या बारिश होगी?",
        language_hint="hi",
        user_phone="+919822012345",
    )
    assert weather_res.decision == "answer"
    assert weather_res.intent == "weather"
    assert "IMD" in weather_res.answer_text

    # 3d. Unanswerable Refusal -> Kisan Call Centre (1800-180-1551)
    refusal_res = pipeline.process(
        text_query="मंगळ ग्रहावर शेती कशी करावी?",
        language_hint="mr",
        user_phone="+919822012345",
    )
    assert refusal_res.decision == "refuse"
    assert "1800-180-1551" in refusal_res.answer_text

    print("ALL SMOKE TESTS PASSED SUCCESSFULLY.")


if __name__ == "__main__":
    run_smoke_tests()
