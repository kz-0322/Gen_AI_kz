"""Unit tests for M8 Live Tools (Agmarknet Mandi Prices & IMD Weather)."""

from src.modules.m8_tools.mandi_tool import MandiPriceTool
from src.modules.m8_tools.weather_tool import WeatherAdvisoryTool
from src.providers.mandi import MandiPriceProvider


def test_mandi_tool_returns_data_as_of_timestamp():
    tool = MandiPriceTool()
    res = tool.execute(commodity="Cotton", mandi="Akola", language="mr")

    assert res["found"] is True
    assert res["commodity"] == "Cotton"
    assert res["mandi"] == "Akola"
    assert res["modal_price"] > 0
    # Must have 'data_as_of' date in structured payload and formatted text
    assert "data_as_of" in res
    assert res["data_as_of"] == "2024-11-20"
    assert "2024-11-20" in res["formatted_text"]
    assert "Agmarknet" in res["formatted_text"]


def test_mandi_tool_caching_and_rate_limiting():
    # Test rate limiter with a small threshold
    provider = MandiPriceProvider(rate_limit_per_minute=2)
    # First 2 requests should succeed
    r1 = provider.get_prices("Soybean", language="hi")
    assert "error" not in r1
    r2 = provider.get_prices("Soybean", language="hi")
    assert "error" not in r2
    # 3rd request should hit rate limit
    r3 = provider.get_prices("Soybean", language="hi")
    assert r3.get("error") == "RATE_LIMIT_EXCEEDED"


def test_weather_tool_returns_data_as_of_timestamp():
    tool = WeatherAdvisoryTool()
    res = tool.execute(location="Nagpur", language="hi")

    assert res["found"] is True
    assert res["location"] == "Nagpur"
    assert "temp_max_c" in res
    assert "data_as_of" in res
    assert res["data_as_of"] == "2024-11-20"
    assert "2024-11-20" in res["formatted_text"]
    assert "IMD" in res["formatted_text"]


def test_weather_tool_marathi_output():
    tool = WeatherAdvisoryTool()
    res = tool.execute(location="Pune", language="mr")
    assert "हवामान" in res["formatted_text"] or "तापमान" in res["formatted_text"]
