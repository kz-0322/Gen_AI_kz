"""Structure-aware chunker preserving section headers, metadata, and chunk overlap."""

import re
from typing import Any, Dict, List

from src.providers.base import ChunkMetadata


class StructureAwareChunker:
    """Splits agricultural documents into semantically coherent, metadata-tagged chunks."""

    def __init__(
        self,
        min_chunk_words: int = 40,
        max_chunk_words: int = 250,
        overlap_words: int = 30,
    ):
        self.min_chunk_words = min_chunk_words
        self.max_chunk_words = max_chunk_words
        self.overlap_words = overlap_words

    def chunk_document(
        self, text: str, doc_metadata: Dict[str, Any]
    ) -> List[Dict[str, Any]]:
        """Split text into structure-aware chunks attaching document metadata."""
        # Split by logical sections (numbers, headers, double newlines)
        sections = re.split(r"\n(?=[१२३४५६७८९0-9]+\.|\bSection\b|###|\*\*|१\.|२\.|३\.)", text)

        raw_chunks = []
        for sec in sections:
            sec = sec.strip()
            if not sec:
                continue
            words = sec.split()
            if len(words) <= self.max_chunk_words:
                raw_chunks.append(sec)
            else:
                # Sliding window chunking with overlap
                start = 0
                while start < len(words):
                    end = min(start + self.max_chunk_words, len(words))
                    sub_chunk = " ".join(words[start:end])
                    raw_chunks.append(sub_chunk)
                    if end == len(words):
                        break
                    start += self.max_chunk_words - self.overlap_words

        # Merge chunks that are too small
        merged_chunks = []
        curr = ""
        for rc in raw_chunks:
            if not curr:
                curr = rc
            elif len((curr + " " + rc).split()) <= self.max_chunk_words:
                curr += "\n\n" + rc
            else:
                merged_chunks.append(curr)
                curr = rc
        if curr:
            merged_chunks.append(curr)

        # Build tagged chunks with ChunkMetadata
        result_chunks = []
        doc_id = doc_metadata.get("doc_id", "DOC-UNKNOWN")
        title = doc_metadata.get("title", "Agricultural Advisory")
        source = doc_metadata.get("source", "Official ICAR/KVK Portal")
        publisher = doc_metadata.get("publisher", "ICAR/KVK")
        crop = doc_metadata.get("crop")
        state = doc_metadata.get("state")
        season = doc_metadata.get("season")
        language = doc_metadata.get("language", "hi")
        date = doc_metadata.get("date", "2024-01-01")
        license_str = doc_metadata.get("licence", "GODL-India")
        approval_status = doc_metadata.get("approval_status", "APPROVED")

        for idx, content in enumerate(merged_chunks):
            chunk_id = f"{doc_id}-CHK-{idx+1:03d}"
            # Prepend context header for dense search context preservation
            header = f"[{title} | स्रोत: {publisher} | फसल/पीक: {crop or 'सामान्य'}]\n"
            full_content = header + content

            metadata = ChunkMetadata(
                chunk_id=chunk_id,
                doc_id=doc_id,
                title=title,
                source=source,
                publisher=publisher,
                crop=crop,
                state=state,
                season=season,
                language=language,
                date=date,
                version="v1",
                license=license_str,
                approval_status=approval_status,
            )

            result_chunks.append({
                "chunk_id": chunk_id,
                "doc_id": doc_id,
                "title": title,
                "content": full_content,
                "metadata": metadata,
            })

        return result_chunks
