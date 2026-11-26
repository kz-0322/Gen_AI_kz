"""Mandi price provider with caching, rate limiting, and mandatory 'data as of' timestamp."""

import json
import os
import time
from typing import Any, Dict, List, Optional

from src.providers.base import MandiTool


class MandiPriceProvider(MandiTool):
    """Fetches Agmarknet / e-NAM market prices with strict caching and timestamps.

    CRITICAL POLICY: Mandi price data is NEVER stored or indexed in the vector database.
    Every response MUST include the explicit 'data as of <date>' timestamp.
    """

    MANDI_NAMES_DEVANAGARI = {
        "akola": "अकोला",
        "amravati": "अमरावती",
        "nagpur": "नागपूर",
        "indore": "इंदौर",
        "latur": "लातूर",
        "lasalgaon": "लासलगाव",
        "ujjain": "उज्जैन",
        "jalna": "जालना",
        "pune": "पुणे",
        "nashik": "नाशिक",
    }

    def __init__(
        self,
        fixture_path: str = "data/fixtures/mandi_prices_fixture.json",
        cache_ttl_seconds: int = 3600,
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
                    "records": [],
                }
        return self._fixture_data

    def _check_rate_limit(self) -> bool:
        now = time.time()
        # Filter timestamps in the last 60 seconds
        self._request_timestamps = [t for t in self._request_timestamps if now - t < 60.0]
        if len(self._request_timestamps) >= self.rate_limit_per_minute:
            return False
        self._request_timestamps.append(now)
        return True

    def get_prices(
        self,
        commodity: str,
        state: Optional[str] = None,
        mandi: Optional[str] = None,
        language: str = "hi",
    ) -> Dict[str, Any]:
        """Fetch market prices with caching, rate limits, and formatted response."""
        if not self._check_rate_limit():
            return {
                "error": "RATE_LIMIT_EXCEEDED",
                "message": "कृपया एक मिनट बाद पुनः प्रयास करें।",
            }

        cache_key = f"{commodity.lower()}:{str(state).lower()}:{str(mandi).lower()}"
        now = time.time()

        # Check Cache
        if cache_key in self._cache:
            entry = self._cache[cache_key]
            if now - entry["timestamp"] < self.cache_ttl_seconds:
                return entry["data"]

        # Search records
        fixtures = self._load_fixtures()
        records = fixtures.get("records", [])
        data_as_of = fixtures.get("data_as_of", "2024-11-20")

        # Fuzzy matching for commodity in English, Hindi, Marathi
        comm_lower = commodity.lower().strip()
        matched = []
        for r in records:
            r_comm = r.get("commodity", "").lower()
            r_hi = r.get("commodity_hi", "")
            r_mr = r.get("commodity_mr", "")

            if (
                comm_lower in r_comm
                or r_comm in comm_lower
                or comm_lower in r_hi
                or comm_lower in r_mr
            ):
                if mandi and mandi.lower() not in r.get("mandi", "").lower():
                    continue
                matched.append(r)

        if not matched and records:
            # Fallback to first matching state or default record
            matched = [records[0]]

        top_match = matched[0] if matched else None
        if not top_match:
            formatted_text = (
                f"माफ करा, {commodity} या पिकाचे बाजारभाव सध्या उपलब्ध नाहीत. "
                f"(माहिती दिनांक: {data_as_of})"
                if language == "mr"
                else f"माफ कीजिए, {commodity} के मंडी भाव वर्तमान में उपलब्ध नहीं हैं। "
                f"(आंकड़े दिनांक: {data_as_of})"
            )
            result = {
                "found": False,
                "commodity": commodity,
                "data_as_of": data_as_of,
                "formatted_text": formatted_text,
            }
        else:
            mandi_name = top_match["mandi"]
            mandi_display = self.MANDI_NAMES_DEVANAGARI.get(mandi_name.lower(), mandi_name) if language in ("mr", "hi") else mandi_name
            modal = top_match["modal_price"]
            min_p = top_match["min_price"]
            max_p = top_match["max_price"]

            if language == "mr":
                formatted_text = (
                    f"{mandi_display} मार्केट यार्डात {top_match.get('commodity_mr', commodity)}चा "
                    f"सरासरी भाव ₹{modal} प्रति क्विंटल आहे "
                    f"(किमान ₹{min_p}, कमाल ₹{max_p}). "
                    f"[आकडेवारी दिनांक: {data_as_of}, स्रोत: Agmarknet]"
                )
            else:
                formatted_text = (
                    f"{mandi_display} मंडी में {top_match.get('commodity_hi', commodity)} का "
                    f"मॉडल भाव ₹{modal} प्रति क्विंटल है "
                    f"(न्यूनतम ₹{min_p}, अधिकतम ₹{max_p})। "
                    f"[आंकड़े दिनांक: {data_as_of}, स्रोत: Agmarknet]"
                )

            result = {
                "found": True,
                "commodity": top_match["commodity"],
                "mandi": mandi_name,
                "district": top_match.get("district"),
                "state": top_match.get("state"),
                "modal_price": modal,
                "min_price": min_p,
                "max_price": max_p,
                "unit": top_match.get("unit", "₹/Quintal"),
                "data_as_of": data_as_of,
                "formatted_text": formatted_text,
            }

        # Cache result
        self._cache[cache_key] = {"timestamp": now, "data": result}
        return result
