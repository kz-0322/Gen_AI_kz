"""Unit tests for M4 Translation and Glossary Enforcement."""

from src.modules.m4_translation.glossary_manager import GlossaryManager
from src.modules.m4_translation.translator import TranslationService
from src.providers.translation import MockTranslatorProvider


def test_glossary_manager_loads_terms():
    manager = GlossaryManager()
    count = manager.count()
    assert count >= 150  # Must have at least 150 terms


def test_glossary_enforcement_in_translation():
    manager = GlossaryManager()
    provider = MockTranslatorProvider()
    service = TranslationService(provider=provider, glossary_manager=manager)

    # English to Marathi
    res_mr = service.translate_text("The plant has yellow leaves and pink bollworm.", "en", "mr")
    assert "पिवळी पाने" in res_mr.translated_text
    assert "गुलाबी बोंडअळी" in res_mr.translated_text

    # English to Hindi
    res_hi = service.translate_text("The plant has yellow leaves and pink bollworm.", "en", "hi")
    assert "पीली पत्तियां" in res_hi.translated_text
    assert "गुलाबी सुंडी" in res_hi.translated_text


def test_add_or_update_glossary_term():
    manager = GlossaryManager()
    term = manager.add_or_update_term(
        term_id="T999",
        category="crop",
        english="Chia Seeds",
        hindi="चिया बीज",
        marathi="चिया बियाणे",
    )
    assert term["term_id"] == "T999"
    term_map = manager.get_terms_map("en", "mr")
    assert term_map.get("Chia Seeds") == "चिया बियाणे"
