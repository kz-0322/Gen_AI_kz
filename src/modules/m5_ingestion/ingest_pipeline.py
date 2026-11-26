"""Ingestion orchestrator: parses documents, verifies against register, and creates approved chunks."""

import csv
import os
from typing import Any, Dict, List

from src.modules.m5_ingestion.chunker import StructureAwareChunker
from src.modules.m5_ingestion.parser import DocumentParser


class IngestionPipeline:
    """Manages the full document ingestion pipeline for official agricultural guidelines."""

    def __init__(
        self,
        source_register_path: str = "data/source_register.csv",
        documents_dir: str = "data/documents",
    ):
        self.source_register_path = source_register_path
        self.documents_dir = documents_dir
        self.parser = DocumentParser()
        self.chunker = StructureAwareChunker()
        self._seen_hashes = set()

    def load_source_register(self) -> List[Dict[str, str]]:
        """Load document metadata register from CSV."""
        if not os.path.exists(self.source_register_path):
            return []
        rows = []
        with open(self.source_register_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for r in reader:
                rows.append(r)
        return rows

    def run_ingestion(self, only_approved: bool = True) -> Dict[str, Any]:
        """Ingest all documents registered in source_register.csv.

        Enforces:
        - SHA-256 deduplication
        - Structure-aware chunking
        - Approval status filtering (only approved content indexed)
        """
        records = self.load_source_register()
        processed_docs = 0
        skipped_docs = 0
        total_chunks = 0
        all_chunks = []

        for record in records:
            doc_id = record["doc_id"]
            file_path = record.get("file_path") or os.path.join(self.documents_dir, f"{doc_id}.txt")

            if not os.path.exists(file_path):
                skipped_docs += 1
                continue

            approval_status = record.get("approval_status", "APPROVED")
            if only_approved and approval_status != "APPROVED":
                skipped_docs += 1
                continue

            # Parse file
            parsed = self.parser.parse_file(file_path)
            sha256 = parsed["sha256"]

            # Deduplication check
            if sha256 in self._seen_hashes:
                skipped_docs += 1
                continue
            self._seen_hashes.add(sha256)

            # Generate structure-aware chunks
            chunks = self.chunker.chunk_document(parsed["cleaned_text"], record)
            all_chunks.extend(chunks)
            total_chunks += len(chunks)
            processed_docs += 1

        return {
            "processed_documents": processed_docs,
            "skipped_documents": skipped_docs,
            "total_chunks": total_chunks,
            "chunks": all_chunks,
        }
