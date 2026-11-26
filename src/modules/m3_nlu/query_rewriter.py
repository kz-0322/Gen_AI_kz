"""Code-mixed handling (Hinglish/Maranglish) and query rewriting into canonical search forms."""

import re
from typing import Tuple


class QueryRewriter:
    """Detects code-mixed input (e.g. 'cotton me yellow leaves') and rewrites to canonical Devanagari."""

    # Transliteration & code-mixed mappings for frequent agricultural expressions
    CODE_MIXED_RULES = [
        # Hinglish / Maranglish to Marathi
        (r"\bkapus\b.*\b(pivele|piwle|pivli)\b.*\b(pane|paan)\b", "कापूस पिकात पाने पिवळी पडणे उपाय", "mr"),
        (r"\bkapas\b.*\b(peeli|pili)\b.*\b(patti|patta)\b", "कपास में पीली पत्ती का प्रबंधन", "hi"),
        (r"\bcotton\b.*\byellow\s*leaves\b", "कापूस पाने पिवळी पडणे मॅग्नेशियम सल्फेट", "mr"),
        (r"\bgulabi\s*bondali\b", "गुलाबी बोंडअळी नियंत्रण", "mr"),
        (r"\bgulabi\s*sundi\b", "गुलाबी सुंडी नियंत्रण", "hi"),
        (r"\bpink\s*bollworm\b", "गुलाबी बोंडअळी व्यवस्थापन कामगंध सापळे", "mr"),
        (r"\bwheat\b.*\brust\b", "गेहूं पीला रतुआ रोकथाम", "hi"),
        (r"\bgehun\b.*\brust\b", "गेहूं पीला रतुआ रोकथाम", "hi"),
        (r"\bsoybean\b.*\brust\b", "सोयाबीन तांबेरा रोग नियंत्रण", "mr"),
        (r"\bmandi\s*bhav\b", "मंडी बाजारभाव", "hi"),
    ]

    def is_code_mixed(self, text: str) -> bool:
        """Check if text contains mixed Latin script and Indic tokens or transliterated Hindi/Marathi."""
        has_latin = bool(re.search(r"[a-zA-Z]", text))
        has_indic = bool(re.search(r"[\u0900-\u097F]", text))
        if has_latin and has_indic:
            return True
        # Check Latin phonetics for common Hindi/Marathi terms
        if has_latin:
            latin_lower = text.lower()
            indicators = ["kapas", "kapus", "patti", "pane", "bhav", "kisan", "spray", "sundi", "bondali"]
            if any(ind in latin_lower for ind in indicators):
                return True
        return False

    def rewrite_query(self, text: str, default_language: str = "hi") -> Tuple[str, str, bool]:
        """Rewrite query into canonical Devanagari form.

        Returns:
            (canonical_query, detected_language, was_rewritten)
        """
        text_lower = text.lower()

        for pattern, replacement, lang in self.CODE_MIXED_RULES:
            if re.search(pattern, text_lower):
                return replacement, lang, True

        # If already Devanagari, return as-is
        if re.search(r"[\u0900-\u097F]", text):
            # Check if Marathi specific markers exist (e.g. 'आहे', 'करावे', 'पडले', 'कापूस')
            is_marathi = bool(re.search(r"\b(आहे|आहेत|करावे|पडले|कापूस|गहू|भात|हरभरा)\b", text))
            lang = "mr" if is_marathi else default_language
            return text.strip(), lang, False

        return text.strip(), default_language, False
