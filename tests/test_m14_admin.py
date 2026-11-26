"""Unit tests for M14 Admin Console API and Role-Based Access Control."""

from fastapi.testclient import TestClient

from src.api.main import app


def test_admin_rbac_document_approval():
    client = TestClient(app)

    # 1. Analyst cannot approve documents (403 Forbidden)
    res_analyst = client.post(
        "/api/v1/admin/documents/approval",
        headers={"X-Admin-Role": "analyst"},
        json={"doc_id": "DOC-COT-01", "status": "APPROVED"},
    )
    assert res_analyst.status_code == 403

    # 2. Admin can approve documents (200 OK)
    res_admin = client.post(
        "/api/v1/admin/documents/approval",
        headers={"X-Admin-Role": "admin"},
        json={"doc_id": "DOC-COT-01", "status": "APPROVED"},
    )
    assert res_admin.status_code == 200
    assert res_admin.json()["new_approval_status"] == "APPROVED"


def test_admin_glossary_crud():
    client = TestClient(app)

    # Add new term with reviewer role
    term_payload = {
        "term_id": "T888",
        "category": "pest",
        "english": "Stem Fly",
        "hindi": "तना मक्खी",
        "marathi": "खोड माशी",
    }
    res = client.post(
        "/api/v1/admin/glossary",
        headers={"X-Admin-Role": "reviewer"},
        json=term_payload,
    )
    assert res.status_code == 200
    assert res.json()["term"]["marathi"] == "खोड माशी"


def test_admin_low_confidence_review_queue():
    client = TestClient(app)

    # List queue
    res = client.get("/api/v1/admin/reviews", headers={"X-Admin-Role": "reviewer"})
    assert res.status_code == 200
    reviews = res.json()
    assert len(reviews) >= 1

    # Resolve review and push to eval set
    rev_id = reviews[0]["review_id"]
    resolve_res = client.post(
        "/api/v1/admin/reviews/resolve",
        headers={"X-Admin-Role": "reviewer"},
        json={
            "review_id": rev_id,
            "corrected_answer": "चांगली फवारणी करावी.",
            "push_to_eval": True,
        },
    )
    assert resolve_res.status_code == 200
    assert resolve_res.json()["pushed_to_eval"] is True
