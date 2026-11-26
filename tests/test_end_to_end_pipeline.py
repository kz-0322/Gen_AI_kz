"""End-to-End integration tests for the 11-step agricultural assistant pipeline."""

from src.api.routes_simulator import get_pipeline


def test_end_to_end_marathi_cotton_yellow_leaves():
    pipeline = get_pipeline()
    query = "कापूस पिकात पाने पिवळी का पडतात आणि काय उपाय करावा?"

    result = pipeline.process(
        text_query=query,
        language_hint="mr",
        user_phone="+919822012345",
    )

    assert result.decision == "answer"
    assert result.intent in ("pest_disease", "crop_advice")
    assert "कापूस" in result.answer_text or "मॅग्नेशियम" in result.answer_text
    assert len(result.sources_cited) >= 1
    assert result.total_latency_ms > 0
    # Must have traced 11 steps (or recorded step traces)
    assert len(result.step_traces) >= 5
    assert result.confidence_score >= 0.70


def test_end_to_end_mandi_price_query():
    pipeline = get_pipeline()
    query = "अकोला मार्केट मध्ये कापूस चा काय भाव आहे?"

    result = pipeline.process(
        text_query=query,
        language_hint="mr",
        user_phone="+919822012345",
    )

    assert result.decision == "answer"
    assert result.intent == "market_price"
    assert "अकोला" in result.answer_text
    assert "2024-11-20" in result.answer_text  # data as of timestamp
    assert "Agmarknet" in result.answer_text


def test_end_to_end_weather_advisory_query():
    pipeline = get_pipeline()
    query = "नागपूर में मौसम कैसा रहेगा क्या बारिश होगी?"

    result = pipeline.process(
        text_query=query,
        language_hint="hi",
        user_phone="+919822012345",
    )

    assert result.decision == "answer"
    assert result.intent == "weather"
    assert "नागपुर" in result.answer_text or "Nagpur" in result.answer_text
    assert "2024-11-20" in result.answer_text
    assert "IMD" in result.answer_text


def test_end_to_end_unanswerable_refusal():
    pipeline = get_pipeline()
    query = "मंगळ ग्रहावर शेती कशी करावी?"

    result = pipeline.process(
        text_query=query,
        language_hint="mr",
        user_phone="+919822012345",
    )

    assert result.decision == "refuse"
    assert "1800-180-1551" in result.answer_text  # Must refer to Kisan Call Centre
    assert "किसान कॉल सेंटर" in result.answer_text
