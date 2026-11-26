"""Translation Service enforcing strict domain glossary protection."""

from typing import Optional

from src.modules.m4_translation.glossary_manager import GlossaryManager
from src.providers.base import TranslationResult, TranslatorProvider


class TranslationService:
    """Manages language translation with strict agricultural terminology enforcement."""

    def __init__(
        self,
        provider: TranslatorProvider,
        glossary_manager: Optional[GlossaryManager] = None,
    ):
        self.provider = provider
        self.glossary_manager = glossary_manager or GlossaryManager()

    def translate_text(
        self,
        text: str,
        source_lang: str,
        target_lang: str,
    ) -> TranslationResult:
        """Translate text enforcing glossary terms for the language pair."""
        if source_lang == target_lang or not text.strip():
            return TranslationResult(
                translated_text=text,
                source_language=source_lang,
                target_language=target_lang,
                glossary_terms_applied=[],
            )

        # Get relevant glossary mapping
        term_map = self.glossary_manager.get_terms_map(source_lang, target_lang)

        # Execute translation with glossary enforcement
        result = self.provider.translate(
            text=text,
            source_lang=source_lang,
            target_lang=target_lang,
            glossary=term_map,
        )

        return result
