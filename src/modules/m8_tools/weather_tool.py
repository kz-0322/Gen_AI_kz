"""M8 Weather Tool orchestrator with isolation guarantees."""

from typing import Any, Dict, Optional

from src.providers.weather import WeatherProvider


class WeatherAdvisoryTool:
    """Orchestrates weather forecast and agro-advisory lookups.

    SAFETY RULE: Weather forecasts are NEVER stored in the vector database.
    """

    def __init__(self, provider: Optional[WeatherProvider] = None):
        self.provider = provider or WeatherProvider()

    def execute(
        self,
        location: str,
        state: Optional[str] = None,
        language: str = "hi",
    ) -> Dict[str, Any]:
        """Execute weather query."""
        return self.provider.get_weather(
            location=location,
            state=state,
            language=language,
        )
