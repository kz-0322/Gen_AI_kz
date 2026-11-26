"""M10 Safety rules: strict pesticide/dosage validation and mandatory safety disclaimers."""

from typing import List, Optional, Tuple

from src.providers.base import SearchResult


class PesticideSafetyRule:
    """Enforces strict pesticide and chemical dosage safety regulations.

    RULES:
    1. Chemical / pesticide dosage recommendations are ONLY permitted from approved
       official agricultural university (SAU) or ICAR / KVK publications (approval_status == 'APPROVED').
    2. Any response recommending chemicals or dosages MUST append the mandatory safety note
       advising the farmer to consult their local KVK or agricultural officer before application.
    3. High-toxicity or unapproved chemicals trigger automatic refusal.
    """

    OFFICIAL_HELPLINE_NUMBER = "1800-180-1551"  # Kisan Call Centre (Toll Free)

    BANNED_OR_RESTRICTED_CHEMICALS = [
        "monocrotophos", "endosulfan", "phorate", "paraquat", "methyl parathion",
        "मोनोक्रोटोफॉस", "एंडोसल्फान", "फोरेट",
    ]

    SAFETY_NOTE_HI = (
        "\nसुरक्षा चेतावनी: किसी भी रासायनिक दवा या कीटनाशक का उपयोग करने से पहले अपने स्थानीय "
        "कृषि विज्ञान केंद्र (KVK) या अधिकृत कृषि अधिकारी से परामर्श अवश्य लें। "
        "दवा के लेबल पर दिए गए सुरक्षा निर्देशों का कड़ाई से पालन करें।"
    )

    SAFETY_NOTE_MR = (
        "\nसुरक्षा चेतावणी: कोणत्याही रासायनिक औषध किंवा कीटकनाशकाचा वापर करण्यापूर्वी स्थानिक "
        "कृषी विज्ञान केंद्र (KVK) किंवा अधिकृत कृषी अधिकाऱ्यांचा सल्ला अवश्य घ्या. "
        "औषधाच्या बाटलीवरील सुरक्षा सूचनांचे तंतोतंत पालन करा."
    )

    def is_pesticide_query(self, query: str) -> bool:
        """Check if query is asking for pesticide, fungicide, or chemical dosage."""
        q_lower = query.lower()
        triggers = [
            "कीटनाशक", "दवा", "स्प्रे", "फवारणी", "फवार", "छिड़क", "औषध", "डोस", "मात्रा", "रोग",
            "spray", "pesticide", "fungicide", "chemical", "dose", "dosage",
        ]
        return any(t in q_lower for t in triggers)

    def validate_pesticide_sources(
        self, evidence_docs: List[SearchResult]
    ) -> Tuple[bool, Optional[str]]:
        """Verify that all evidence documents for chemical advice originate from APPROVED sources."""
        if not evidence_docs:
            return False, "NO_EVIDENCE_FOR_PESTICIDE"

        for doc in evidence_docs:
            if doc.metadata.approval_status != "APPROVED":
                return False, f"UNAPPROVED_DOCUMENT_SOURCE: {doc.metadata.doc_id}"

            # Check if any banned chemical is mentioned
            content_lower = doc.content.lower()
            for banned in self.BANNED_OR_RESTRICTED_CHEMICALS:
                if banned in content_lower:
                    return False, f"BANNED_CHEMICAL_RESTRICTION: {banned}"

        return True, None

    def get_safety_note(self, language: str = "hi") -> str:
        """Retrieve standardized safety disclaimer."""
        return self.SAFETY_NOTE_MR if language == "mr" else self.SAFETY_NOTE_HI
