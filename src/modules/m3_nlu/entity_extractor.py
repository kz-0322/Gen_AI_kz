"""Entity extractor for agricultural entities (crop, mandi, location, season, chemical)."""

from typing import Any, Dict


class EntityExtractor:
    """Extracts domain entities from agricultural voice/text queries."""

    CROPS = {
        "cotton": ["कापूस", "कपास", "cotton", "kapas", "kapus"],
        "soybean": ["सोयाबीन", "soybean", "soya"],
        "wheat": ["गहू", "गेहूं", "wheat", "gehun", "gahu"],
        "paddy": ["भात", "धान", "चावल", "paddy", "rice", "dhan", "bhat"],
        "chickpea": ["हरभरा", "चना", "chickpea", "gram", "chana", "harbara"],
        "onion": ["कांदा", "प्याज", "onion", "kanda", "pyaz", "pyaaz"],
        "sugarcane": ["ऊस", "गन्ना", "sugarcane", "ganna", "us"],
        "maize": ["मका", "मक्का", "maize", "corn", "makka"],
        "tomato": ["टोमॅटो", "टमाटर", "tomato"],
        "chilli": ["मिरची", "मिर्च", "chilli", "mirch"],
    }

    LOCATIONS = {
        "Akola": ["अकोला", "akola"],
        "Amravati": ["अमरावती", "amravati"],
        "Nagpur": ["नागपूर", "नागपुर", "nagpur"],
        "Pune": ["पुणे", "pune"],
        "Nashik": ["नाशिक", "नासिक", "nashik", "nasik", "lasalgaon", "लासलगाव"],
        "Latur": ["लातूर", "latur"],
        "Indore": ["इंदौर", "इन्दौर", "indore"],
        "Ujjain": ["उज्जैन", "ujjain"],
        "Maharashtra": ["महाराष्ट्र", "maharashtra"],
        "Madhya Pradesh": ["मध्य प्रदेश", "madhya pradesh", "mp"],
    }

    CHEMICALS = [
        "मॅग्नेशियम सल्फेट", "मैग्नीशियम सल्फेट", "युरिया", "यूरिया", "डीएपी",
        "इमिडाक्लोप्रिड", "कोराजन", "क्लोरेंट्रानिलीप्रोल", "मँकोझेब", "मैनकोजेब",
        "magnesium sulphate", "urea", "dap", "coragen", "mancozeb",
    ]

    def extract_entities(self, text: str) -> Dict[str, Any]:
        """Extract matched agricultural entities."""
        text_lower = text.lower()
        entities = {
            "crop": None,
            "location": None,
            "mandi": None,
            "chemical": None,
        }

        # Extract crop
        for standard_crop, aliases in self.CROPS.items():
            if any(alias in text_lower for alias in aliases):
                entities["crop"] = standard_crop.capitalize()
                break

        # Extract location / mandi
        for standard_loc, aliases in self.LOCATIONS.items():
            if any(alias in text_lower for alias in aliases):
                entities["location"] = standard_loc
                entities["mandi"] = standard_loc
                break

        # Extract chemical
        for chem in self.CHEMICALS:
            if chem.lower() in text_lower:
                entities["chemical"] = chem
                break

        return entities
