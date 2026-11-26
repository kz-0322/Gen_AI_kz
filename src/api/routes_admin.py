"""Admin REST API routes implementing Role-Based Access Control (RBAC)."""

from typing import Optional

from fastapi import APIRouter, Depends, Header, HTTPException
from pydantic import BaseModel

from src.config import get_settings
from src.modules.m14_admin.admin_service import AdminService

router = APIRouter(prefix="/api/v1/admin", tags=["Admin Console"])
settings = get_settings()
admin_service = AdminService()


class RoleContext(BaseModel):
    user_id: str
    role: str  # 'admin' | 'reviewer' | 'analyst'


def get_current_role(
    x_admin_role: str = Header("admin", alias="X-Admin-Role"),
    x_admin_key: Optional[str] = Header(None, alias="X-Admin-Key"),
) -> RoleContext:
    """Enforce API key and extract RBAC role context."""
    if settings.APP_ENV == "production" and x_admin_key != settings.ADMIN_API_KEY:
        raise HTTPException(status_code=401, detail="Invalid admin API key")
    role = x_admin_role.lower() if x_admin_role in ("admin", "reviewer", "analyst") else "analyst"
    return RoleContext(user_id="operator", role=role)


class StatusUpdateRequest(BaseModel):
    doc_id: str
    status: str  # APPROVED | PENDING_REVIEW | REJECTED


class GlossaryTermRequest(BaseModel):
    term_id: str
    category: str
    english: str
    hindi: str
    marathi: str


class ReviewResolutionRequest(BaseModel):
    review_id: str
    corrected_answer: str
    push_to_eval: bool = False


@router.get("/documents")
async def list_documents(role: RoleContext = Depends(get_current_role)):
    """List documents with approval status."""
    return admin_service.list_documents()


@router.post("/documents/approval")
async def update_doc_status(
    req: StatusUpdateRequest,
    role: RoleContext = Depends(get_current_role),
):
    """Update document approval status (requires admin role)."""
    if role.role != "admin":
        raise HTTPException(status_code=403, detail="Only 'admin' role can approve or reject documents")
    success = admin_service.update_document_approval(req.doc_id, req.status)
    if not success:
        raise HTTPException(status_code=404, detail="Document not found")
    return {"status": "SUCCESS", "doc_id": req.doc_id, "new_approval_status": req.status}


@router.get("/glossary")
async def get_glossary(role: RoleContext = Depends(get_current_role)):
    """Retrieve full agricultural glossary (150+ terms)."""
    return admin_service.glossary_manager.load_glossary()


@router.post("/glossary")
async def add_or_update_glossary(
    req: GlossaryTermRequest,
    role: RoleContext = Depends(get_current_role),
):
    """Add or update glossary term (requires admin or reviewer role)."""
    if role.role not in ("admin", "reviewer"):
        raise HTTPException(status_code=403, detail="Requires 'admin' or 'reviewer' role to modify glossary")
    term = admin_service.glossary_manager.add_or_update_term(
        term_id=req.term_id,
        category=req.category,
        english=req.english,
        hindi=req.hindi,
        marathi=req.marathi,
    )
    return {"status": "SUCCESS", "term": term}


@router.get("/reviews")
async def list_review_queue(role: RoleContext = Depends(get_current_role)):
    """List low-confidence conversations awaiting agronomist review."""
    return admin_service.list_review_queue()


@router.post("/reviews/resolve")
async def resolve_review(
    req: ReviewResolutionRequest,
    role: RoleContext = Depends(get_current_role),
):
    """Correct answer and push to evaluation set (requires reviewer or admin)."""
    if role.role not in ("admin", "reviewer"):
        raise HTTPException(status_code=403, detail="Requires 'admin' or 'reviewer' role")
    success = admin_service.resolve_review_item(
        review_id=req.review_id,
        corrected_answer=req.corrected_answer,
        push_to_eval=req.push_to_eval,
    )
    if not success:
        raise HTTPException(status_code=404, detail="Review item not found")
    return {"status": "RESOLVED", "review_id": req.review_id, "pushed_to_eval": req.push_to_eval}
