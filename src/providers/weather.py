"""Weather advisory provider with caching, rate limiting, and mandatory 'data as of' timestamp."""

import json
import os
import time
from typing import Any, Dict, List, Optional

from src.providers.base import WeatherTool


class WeatherProvider(WeatherTool):
    """Fetches IMD / Agro-meteorological weather forecasts with strict caching and timestamps.

    CRITICAL POLICY: Weather forecast data is NEVER stored or indexed in the vector database.
    Every response MUST include the explicit 'data as of <date>' timestamp.
    """

    def __init__(
        self,
        fixture_path: str = "data/fixtures/weather_fixture.json",
        cache_ttl_seconds: int = 1800,
        rate_limit_per_minute: int = 30,
    ):
        self.fixture_path = fixture_path
        self.cache_ttl_seconds = cache_ttl_seconds
        self.rate_limit_per_minute = rate_limit_per_minute

        self._cache: Dict[str, Dict[str, Any]] = {}
        self._request_timestamps: List[float] = []
        self._fixture_data: Optional[Dict[str, Any]] = None

    def _load_fixtures(self) -> Dict[str, Any]:
        if self._fixture_data is None:
            if os.path.exists(self.fixture_path):
                with open(self.fixture_path, "r", encoding="utf-8") as f:
                    self._fixture_data = json.load(f)
            else:
                self._fixture_data = {
                    "data_as_of": "2024-11-20",
                    "districts": {},
                }
        return self._fixture_data

    def _check_rate_limit(self) -> bool:
        now = time.time()
        self._request_timestamps = [t for t in self._request_timestamps if now - t < 60.0]
        if len(self._request_timestamps) >= self.rate_limit_per_minute:
            return False
        self._request_timestamps.append(now)
        return True

    def get_weather(
        self,
        location: str,
        state: Optional[str] = None,
        language: str = "hi",
    ) -> Dict[str, Any]:
        """Fetch weather advisory with caching and formatted spoken response."""
        if not self._check_rate_limit():
            return {
                "error": "RATE_LIMIT_EXCEEDED",
                "message": "कृपया एक मिनट बाद पुनः प्रयास करें।",
            }

        cache_key = f"{location.lower().strip()}:{str(state).lower()}"
        now = time.time()

        # Check Cache
        if cache_key in self._cache:
            entry = self._cache[cache_key]
            if now - entry["timestamp"] < self.cache_ttl_seconds:
                return entry["data"]

        fixtures = self._load_fixtures()
        districts = fixtures.get("districts", {})
        data_as_of = fixtures.get("data_as_of", "2024-11-20")

        # Match location against district keys
        matched_key = None
        loc_clean = location.lower().strip()
        for d in districts:
            if d.lower() in loc_clean or loc_clean in d.lower():
                matched_key = d
                break

        if not matched_key:
            # Default to Nagpur if in Maharashtra or first available
            matched_key = "Nagpur" if "Nagpur" in districts else list(districts.keys())[0]

        w_data = districts[matched_key]
        temp_max = w_data.get("temp_max_c", 30.0)
        temp_min = w_data.get("temp_min_c", 18.0)
        rain_prob = w_data.get("rainfall_prob_percent", 0)

        if language == "mr":
            advisory = w_data.get("advisory_mr", "")
            formatted_text = (
                f"{matched_key} येथे कमाल तापमान {temp_max}°C आणि किमान {temp_min}°C राहण्याचा अंदाज आहे. "
                f"पावसाची शक्यता {rain_prob}% आहे. {advisory} "
                f"[हवामान अंदाज दिनांक: {data_as_of}, स्रोत: IMD]"
            )
        else:
            advisory = w_data.get("advisory_hi", "")
            formatted_text = (
                f"{matched_key} में अधिकतम तापमान {temp_max}°C और न्यूनतम {temp_min}°C रहने का अनुमान है। "
                f"बारिश की संभावना {rain_prob}% है। {advisory} "
                f"[मौसम पूर्वानुमान दिनांक: {data_as_of}, स्रोत: IMD]"
            )

        result = {
            "found": True,
            "location": matched_key,
            "state": w_data.get("state"),
            "temp_max_c": temp_max,
            "temp_min_c": temp_min,
            "rainfall_prob_percent": rain_prob,
            "data_as_of": data_as_of,
            "formatted_text": formatted_text,
        }

        self._cache[cache_key] = {"timestamp": now, "data": result}
        return result
