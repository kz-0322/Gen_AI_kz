"""Indic text normalizer for Hindi and Marathi speech transcripts."""

import re
import unicodedata


class IndicTextNormalizer:
    """Normalizes Hindi and Marathi Devanagari text, removes filler words, and standardizes numbers."""

    # Common spoken filler words in rural Hindi and Marathi conversations
    FILLER_WORDS = {
        "hi": ["अरे", "मतलब", "यानी", "हं", "हाँ", "अच्छा", "तो", "भैया", "साहब"],
        "mr": ["अरे", "म्हणजे", "हो", "बरं", "तर", "दादा", "साहेब", "काय"],
    }

    # Number word to digit replacement map
    NUMBERS_MAP = {
        "एक": "1", "दोन": "2", "दो": "2", "तीन": "3", "चार": "4",
        "पांच": "5", "पाच": "5", "छह": "6", "सहा": "6", "सात": "7",
        "आठ": "8", "नौ": "9", "नऊ": "9", "दस": "10", "दहा": "10",
        "बीस": "20", "वीस": "20", "पचास": "50", "पन्नास": "50", "सौ": "100", "शंभर": "100",
    }

    def normalize(self, text: str, language: str = "hi") -> str:
        """Apply Unicode normalization, punctuation cleaning, and filler word stripping."""
        if not text:
            return ""

        # Unicode NFC normalization
        text = unicodedata.normalize("NFC", text)

        # Standardize Devanagari punctuation (danda to dot, remove English commas inside Indic words)
        text = text.replace("।", "। ")
        text = re.sub(r"[^\w\s\u0900-\u097F\.\?,।]", " ", text)

        # Remove excessive spaces
        tokens = text.split()

        # Remove filler words
        fillers = set(self.FILLER_WORDS.get(language, self.FILLER_WORDS["hi"]))
        cleaned_tokens = []
        for t in tokens:
            if t in fillers and len(cleaned_tokens) == 0:
                # Strip leading fillers
                continue
            cleaned_tokens.append(self.NUMBERS_MAP.get(t, t))

        normalized_text = " ".join(cleaned_tokens)
        return normalized_text.strip()
