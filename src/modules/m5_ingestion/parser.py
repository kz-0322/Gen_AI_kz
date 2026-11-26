"""Document parser and text normalizer with OCR cleaning and SHA-256 deduplication."""

import hashlib
import os
import re
from typing import Any, Dict


class DocumentParser:
    """Parses agricultural advisory documents from disk (text, markdown, PDF)."""

    @staticmethod
    def compute_sha256(content: str) -> str:
        """Compute SHA-256 hash of document string."""
        return hashlib.sha256(content.encode("utf-8")).hexdigest()

    @staticmethod
    def clean_text(text: str) -> str:
        """Clean OCR noise, weird line breaks, and excessive whitespace."""
        # Normalize line endings
        text = text.replace("\r\n", "\n").replace("\r", "\n")
        # Remove repeated hyphens or OCR artifacts
        text = re.sub(r"-{3,}", "---", text)
        text = re.sub(r"_{3,}", "___", text)
        # Collapse excessive blank lines
        text = re.sub(r"\n{3,}", "\n\n", text)
        # Collapse multiple spaces
        text = re.sub(r"[ \t]+", " ", text)
        return text.strip()

    def parse_file(self, file_path: str) -> Dict[str, Any]:
        """Read and parse document file, returning cleaned text and SHA-256."""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        ext = os.path.splitext(file_path)[1].lower()

        if ext in (".txt", ".md", ".csv"):
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                raw_text = f.read()
        elif ext == ".pdf":
            # Attempt PyMuPDF or pypdf extraction if available
            try:
                import fitz  # PyMuPDF
                doc = fitz.open(file_path)
                pages = [page.get_text() for page in doc]
                raw_text = "\n\n".join(pages)
            except Exception:
                # Fallback to plain binary/text read
                with open(file_path, "rb") as f:
                    raw_bytes = f.read()
                raw_text = raw_bytes.decode("utf-8", errors="ignore")
        else:
            with open(file_path, "r", encoding="utf-8", errors="replace") as f:
                raw_text = f.read()

        cleaned_text = self.clean_text(raw_text)
        sha256 = self.compute_sha256(cleaned_text)

        return {
            "file_path": file_path,
            "raw_text": raw_text,
            "cleaned_text": cleaned_text,
            "sha256": sha256,
            "file_size": os.path.getsize(file_path),
        }
