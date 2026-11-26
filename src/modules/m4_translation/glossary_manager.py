"""Glossary Manager for managing and applying agricultural domain terms across Hindi, Marathi, and English."""

import csv
import os
from typing import Dict, List


class GlossaryManager:
    """Loads, edits, and provides glossary lookups for 150+ agricultural terms."""

    def __init__(self, glossary_csv_path: str = "data/glossary.csv"):
        self.glossary_csv_path = glossary_csv_path
        self._terms: List[Dict[str, str]] = []
        self.load_glossary()

    def load_glossary(self) -> List[Dict[str, str]]:
        if not os.path.exists(self.glossary_csv_path):
            self._terms = []
            return self._terms

        rows = []
        with open(self.glossary_csv_path, "r", encoding="utf-8") as f:
            reader = csv.DictReader(f)
            for r in reader:
                rows.append(r)
        self._terms = rows
        return self._terms

    def count(self) -> int:
        return len(self._terms)

    def get_terms_map(self, source_lang: str, target_lang: str) -> Dict[str, str]:
        """Generate dictionary mapping source terms to target terms."""
        lang_col = {"en": "english", "hi": "hindi", "mr": "marathi"}
        src_col = lang_col.get(source_lang, "english")
        tgt_col = lang_col.get(target_lang, "hindi")

        term_map = {}
        for row in self._terms:
            src_val = row.get(src_col, "").strip()
            tgt_val = row.get(tgt_col, "").strip()
            if src_val and tgt_val:
                # Add base term and comma-separated aliases if any
                for alias in src_val.split("/"):
                    alias = alias.strip()
                    if alias:
                        term_map[alias] = tgt_val.split("/")[0].strip()

        return term_map

    def add_or_update_term(
        self,
        term_id: str,
        category: str,
        english: str,
        hindi: str,
        marathi: str,
    ) -> Dict[str, str]:
        """Add new term or update existing term, saving to data/glossary.csv."""
        updated = False
        new_row = {
            "term_id": term_id,
            "category": category,
            "english": english,
            "hindi": hindi,
            "marathi": marathi,
        }

        for idx, row in enumerate(self._terms):
            if row.get("term_id") == term_id or row.get("english").lower() == english.lower():
                self._terms[idx] = new_row
                updated = True
                break

        if not updated:
            self._terms.append(new_row)

        self.save_glossary()
        return new_row

    def save_glossary(self):
        """Write in-memory glossary back to CSV."""
        fieldnames = ["term_id", "category", "english", "hindi", "marathi"]
        with open(self.glossary_csv_path, "w", encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames)
            writer.writeheader()
            writer.writerows(self._terms)
