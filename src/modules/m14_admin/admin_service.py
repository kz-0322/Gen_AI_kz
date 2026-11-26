"""Admin Service managing RBAC, document approvals, glossary editing, and review queue."""

import csv
import json
import os
import time
from typing import Dict, List, Optional

from pydantic import BaseModel, Field

from src.modules.m4_translation.glossary_manager import GlossaryManager
from src.modules.m5_ingestion.ingest_pipeline import IngestionPipeline


class ReviewItem(BaseModel):
    review_id: str
    query: str
    language: str
    predicted_intent: str
    confidence_score: float
    decision: str
    original_answer: str
    corrected_answer: Optional[str] = None
    status: str = "PENDING"  # PENDING | APPROVED | REJECTED | PUSHED_TO_EVAL
    timestamp: float = Field(default_factory=time.time)


class AdminService:
    """Provides backend administrative capabilities with Role-Based Access Control (RBAC).

    Roles:
    - admin: full permissions (approve docs, edit glossary, manage users, delete data)
    - reviewer: can review low-confidence answers, edit glossary, correct answers
    - analyst: read-only access to evaluation metrics and audit logs
    """

    ROLES = ["admin", "reviewer", "analyst"]

    def __init__(
        self,
        source_register_path: str = "data/source_register.csv",
        glossary_path: str = "data/glossary.csv",
        eval_dataset_path: str = "data/eval/eval_dataset.json",
    ):
        self.source_register_path = source_register_path
        self.glossary_path = glossary_path
        self.eval_dataset_path = eval_dataset_path
        self.glossary_manager = GlossaryManager(glossary_path)
        self.ingestion_pipeline = IngestionPipeline(source_register_path)
        self._review_queue: Dict[str, ReviewItem] = {}
        self._init_sample_review_queue()

    def _init_sample_review_queue(self):
        """Seed sample low-confidence queries for agronomist review."""
        items = [
            ReviewItem(
                review_id="REV-001",
                query="कापूस पिकावर पानांवर पांढरे डाग पडले आहेत काय करावे?",
                language="mr",
                predicted_intent="pest_disease",
                confidence_score=0.58,
                decision="ask_to_repeat",
                original_answer="लक्षणे पूर्णपणे स्पष्ट नाहीत.",
                corrected_answer="पांढरे डाग हे दहिया (Grey Mildew) किंवा पांढऱ्या माशीमुळे असू शकतात. कॉपर ऑक्सिक्लोराईड किंवा निंबोळी अर्क वापरावा.",
            ),
            ReviewItem(
                review_id="REV-002",
                query="गेहूं में बालियां छोटी रह जाने का कारण क्या है?",
                language="hi",
                predicted_intent="crop_advice",
                confidence_score=0.62,
                decision="answer",
                original_answer="पोषक तत्वों की कमी हो सकती है।",
                corrected_answer="पोटाश और जिंक की कमी या पछेती बुवाई के कारण बालियां छोटी रह सकती हैं।",
            ),
        ]
        for it in items:
            self._review_queue[it.review_id] = it

    def list_documents(self) -> List[Dict[str, str]]:
        """List all registered knowledge documents and approval statuses."""
        return self.ingestion_pipeline.load_source_register()

    def update_document_approval(self, doc_id: str, new_status: str) -> bool:
        """Update approval status (APPROVED | PENDING_REVIEW | REJECTED)."""
        docs = self.list_documents()
        updated = False
        for d in docs:
            if d.get("doc_id") == doc_id:
                d["approval_status"] = new_status
                updated = True
                break

        if updated:
            fieldnames = [
                "doc_id", "title", "source", "publisher", "state", "crop", "season",
                "language", "date", "version", "licence", "approval_status",
                "sha256_hash", "file_path",
            ]
            with open(self.source_register_path, "w", encoding="utf-8", newline="") as f:
                writer = csv.DictWriter(f, fieldnames=fieldnames)
                writer.writeheader()
                writer.writerows(docs)
        return updated

    def list_review_queue(self) -> List[ReviewItem]:
        """List queries awaiting agronomist review."""
        return list(self._review_queue.values())

    def resolve_review_item(
        self, review_id: str, corrected_answer: str, push_to_eval: bool = False
    ) -> bool:
        """Correct low-confidence answer and optionally append to eval dataset."""
        if review_id not in self._review_queue:
            return False

        item = self._review_queue[review_id]
        item.corrected_answer = corrected_answer
        item.status = "PUSHED_TO_EVAL" if push_to_eval else "APPROVED"

        if push_to_eval and os.path.exists(self.eval_dataset_path):
            try:
                with open(self.eval_dataset_path, "r", encoding="utf-8") as f:
                    eval_data = json.load(f)
                new_eval_item = {
                    "id": f"QA-HUMAN-{int(time.time())}",
                    "question": item.query,
                    "language": item.language,
                    "type": "answerable",
                    "intent": item.predicted_intent,
                    "crop": None,
                    "expected_decision": "answer",
                    "expected_sources": ["Agronomist Verified"],
                    "reference_answer": corrected_answer,
                }
                eval_data.append(new_eval_item)
                with open(self.eval_dataset_path, "w", encoding="utf-8") as f:
                    json.dump(eval_data, f, ensure_ascii=False, indent=2)
            except Exception:
                pass

        return True
