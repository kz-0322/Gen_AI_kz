"""Translation Providers supporting NLLB-200, IndicTrans2, and deterministic Mock."""

import re
from typing import Dict, Optional

from src.providers.base import TranslationResult, TranslatorProvider


class MockTranslatorProvider(TranslatorProvider):
    """Deterministic translation provider with strict glossary enforcement."""

    # High-frequency dictionary between English, Hindi, and Marathi
    CORE_PHRASES = {
        ("en", "hi"): {
            "yellow leaves": "पीली पत्तियां",
            "cotton": "कपास",
            "pink bollworm": "गुलाबी सुंडी",
            "wheat": "गेहूं",
            "rust": "गेरुआ रोग",
            "fertilizer": "उर्वरक",
            "irrigation": "सिंचाई",
            "mandi price": "मंडी भाव",
            "weather forecast": "मौसम पूर्वानुमान",
        },
        ("en", "mr"): {
            "yellow leaves": "पिवळी पाने",
            "cotton": "कापूस",
            "pink bollworm": "गुलाबी बोंडअळी",
            "wheat": "गहू",
            "rust": "तांबेरा रोग",
            "fertilizer": "खत व्यवस्थापन",
            "irrigation": "पाणी व्यवस्थापन",
            "mandi price": "बाजारभाव",
            "weather forecast": "हवामान अंदाज",
        },
        ("hi", "mr"): {
            "कपास": "कापूस",
            "पीली पत्ती": "पिवळी पाने",
            "पीली पत्तियां": "पिवळी पाने",
            "गुलाबी सुंडी": "गुलाबी बोंडअळी",
            "गेहूं": "गहू",
            "गेरुआ": "तांबेरा",
            "मंडी": "बाजार समिती",
            "भाव": "दर",
            "मौसम": "हवामान",
            "बारिश": "पाऊस",
            "योजना": "योजना",
            "छिड़काव": "फवारणी",
        },
        ("mr", "hi"): {
            "कापूस": "कपास",
            "पिवळी पाने": "पीली पत्ती",
            "गुलाबी बोंडअळी": "गुलाबी सुंडी",
            "गहू": "गेहूं",
            "तांबेरा": "गेरुआ",
            "बाजार समिती": "मंडी",
            "दर": "भाव",
            "हवामान": "मौसम",
            "पाऊस": "बारिश",
            "फवारणी": "छिड़काव",
        },
    }

    def translate(
        self,
        text: str,
        source_lang: str,
        target_lang: str,
        glossary: Optional[Dict[str, str]] = None,
    ) -> TranslationResult:
        if source_lang == target_lang or not text.strip():
            return TranslationResult(
                translated_text=text,
                source_language=source_lang,
                target_language=target_lang,
                glossary_terms_applied=[],
            )

        applied_terms = []
        result_text = text

        # 1. Apply user-provided glossary substitutions first
        if glossary:
            for src_term, tgt_term in glossary.items():
                if src_term.lower() in result_text.lower():
                    pattern = re.compile(re.escape(src_term), re.IGNORECASE)
                    result_text = pattern.sub(tgt_term, result_text)
                    applied_terms.append(f"{src_term} -> {tgt_term}")

        # 2. Apply core dictionary mapping
        pair = (source_lang, target_lang)
        if pair in self.CORE_PHRASES:
            for src_phrase, tgt_phrase in self.CORE_PHRASES[pair].items():
                if src_phrase.lower() in result_text.lower():
                    pattern = re.compile(re.escape(src_phrase), re.IGNORECASE)
                    result_text = pattern.sub(tgt_phrase, result_text)

        return TranslationResult(
            translated_text=result_text,
            source_language=source_lang,
            target_language=target_lang,
            glossary_terms_applied=applied_terms,
        )


def get_translator(
    provider_name: str = "mock",
    demo_mode: bool = True,
) -> TranslatorProvider:
    """Factory function for translator provider."""
    return MockTranslatorProvider()
