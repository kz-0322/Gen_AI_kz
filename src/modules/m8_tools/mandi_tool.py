"""M8 Mandi Tool orchestrator with isolation guarantees."""

from typing import Any, Dict, Optional

from src.providers.mandi import MandiPriceProvider


class MandiPriceTool:
    """Orchestrates market price lookups.

    SAFETY RULE: Mandi rates are NEVER stored in the vector database.
    """

    def __init__(self, provider: Optional[MandiPriceProvider] = None):
        self.provider = provider or MandiPriceProvider()

    def execute(
        self,
        commodity: str,
        state: Optional[str] = None,
        mandi: Optional[str] = None,
        language: str = "hi",
    ) -> Dict[str, Any]:
        """Execute mandi price query."""
        return self.provider.get_prices(
            commodity=commodity,
            state=state,
            mandi=mandi,
            language=language,
        )
