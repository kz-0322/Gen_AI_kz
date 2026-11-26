"""Intent Router for 6 agricultural intents with confidence scoring."""

from typing import Tuple


class IntentRouter:
    """Routes user utterances into one of 6 agricultural domain intents:
    1. crop_advice
    2. pest_disease
    3. scheme
    4. market_price
    5. weather
    6. other
    """

    INTENT_KEYWORDS = {
        "market_price": [
            "भाव", "दर", "किंमत", "बाजारभाव", "मंडी", "मार्केट", "क्विंटल", "आवक",
            "bhav", "price", "rate", "mandi", "market", "apmc", "quintal",
        ],
        "weather": [
            "मौसम", "हवामान", "बारिश", "पाऊस", "तापमान", "धूप", "बादल", "गारपीट",
            "weather", "rain", "rainfall", "forecast", "temp", "temperature",
        ],
        "scheme": [
            "योजना", "पीएम-किसान", "पीक विमा", "सब्सिडी", "अनुदान", "विमा", "कार्ड",
            "किस्त", "सन्मान निधी", "scheme", "pm-kisan", "pmfby", "subsidy", "insurance",
            "kcc", "soil health card",
        ],
        "pest_disease": [
            "कीट", "रोग", "अळी", "कीड", "पिवळी पाने", "पीली पत्ती", "पिवळी", "पिवळे",
            "पीली", "पाने", "पत्ती", "सुंडी", "करपा", "तांबेरा", "बोंडअळी", "स्प्रे",
            "फवारणी", "औषध", "दवा", "कीटनाशक", "मुरझान", "उपाय", "काय करावे", "लक्षणे",
            "pest", "disease", "yellow leaves", "spray", "bollworm", "rust", "fungicide",
            "insecticide", "chemical", "dosage",
        ],
        "crop_advice": [
            "पेरणी", "बुवाई", "खत", "खाद", "सिंचाई", "पाणी", "लागवड", "वाण", "किस्म",
            "युरिया", "डीएपी", "sowing", "fertilizer", "irrigation", "cultivation", "variety",
            "spacing", "yield",
        ],
    }

    def route_intent(self, text: str, language: str = "hi") -> Tuple[str, float]:
        """Classify user query into intent with confidence score."""
        text_lower = text.lower()

        scores = {intent: 0 for intent in self.INTENT_KEYWORDS}
        for intent, keywords in self.INTENT_KEYWORDS.items():
            for kw in keywords:
                if kw in text_lower:
                    scores[intent] += 1

        best_intent, max_hits = max(scores.items(), key=lambda x: x[1])

        if max_hits == 0:
            return "other", 0.50

        # Confidence based on hit count
        confidence = min(0.98, 0.65 + (max_hits * 0.12))
        return best_intent, round(confidence, 4)
