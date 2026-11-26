"""Unit tests for M3 NLU (Intent Routing, Entity Extraction, Code-mixed Rewriting)."""

from src.modules.m3_nlu.entity_extractor import EntityExtractor
from src.modules.m3_nlu.intent_router import IntentRouter
from src.modules.m3_nlu.query_rewriter import QueryRewriter


def test_intent_router_all_six_intents():
    router = IntentRouter()

    # 1. crop_advice
    i1, c1 = router.route_intent("गेहूं की बुवाई के समय कितना यूरिया डालना चाहिए?")
    assert i1 == "crop_advice"
    assert c1 >= 0.70

    # 2. pest_disease
    i2, c2 = router.route_intent("कापसावरील गुलाबी बोंडअळीच्या नियंत्रणासाठी कोणता स्प्रे घ्यावा?")
    assert i2 == "pest_disease"
    assert c2 >= 0.70

    # 3. scheme
    i3, c3 = router.route_intent("पीएम किसान सम्मान निधि की अगली किस्त कब आएगी?")
    assert i3 == "scheme"
    assert c3 >= 0.70

    # 4. market_price
    i4, c4 = router.route_intent("अकोला मंडी में आज कपास का क्या भाव चल रहा है?")
    assert i4 == "market_price"
    assert c4 >= 0.70

    # 5. weather
    i5, c5 = router.route_intent("नागपूर मध्ये उद्या पाऊस पडेल का हवामान कसे राहील?")
    assert i5 == "weather"
    assert c5 >= 0.70

    # 6. other
    i6, c6 = router.route_intent("नमस्ते आप कैसे हो?")
    assert i6 == "other"


def test_entity_extractor():
    extractor = EntityExtractor()

    res = extractor.extract_entities("अकोला मार्केट मध्ये कापूस चा काय भाव आहे?")
    assert res["crop"] == "Cotton"
    assert res["location"] == "Akola"
    assert res["mandi"] == "Akola"

    res2 = extractor.extract_entities("कपास में मैग्नीशियम सल्फेट का छिड़काव कब करें?")
    assert res2["crop"] == "Cotton"
    assert "मैग्नीशियम सल्फेट" in res2["chemical"]


def test_code_mixed_rewriting():
    rewriter = QueryRewriter()

    # Hinglish
    assert rewriter.is_code_mixed("cotton me yellow leaves ka spray bataiye") is True
    rewritten_hi, lang_hi, was_rw_hi = rewriter.rewrite_query("cotton me yellow leaves ka spray bataiye")
    assert was_rw_hi is True
    assert "कापूस" in rewritten_hi or "कपास" in rewritten_hi

    # Maranglish
    assert rewriter.is_code_mixed("kapus var pivele pane aale aahet") is True
    rewritten_mr, lang_mr, was_rw_mr = rewriter.rewrite_query("kapus var pivele pane aale aahet")
    assert was_rw_mr is True
    assert lang_mr == "mr"
    assert "कापूस" in rewritten_mr
