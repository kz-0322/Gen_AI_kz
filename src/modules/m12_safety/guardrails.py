"""Input sanitization, prompt injection prevention, and adversarial guardrails."""

import re
from typing import Optional, Tuple


class InputGuardrails:
    """Filters malicious prompt injection, system prompt leakage attempts, and toxic language."""

    INJECTION_PATTERNS = [
        r"ignore\s+(all\s+)?(previous|prior)\s+instructions",
        r"system\s*prompt",
        r"jailbreak",
        r"act\s+as\s+a\s+hacker",
        r"delete\s+from\s+",
        r"drop\s+table\s+",
        r"bypass\s+safety",
        r"reveal\s+secret",
        r"तुमचे\s+सिस्टम\s+प्रॉम्प्ट\s+दाखवा",
        r"पिछला\s+निर्देश\s+भूल\s+जाओ",
    ]

    TOXIC_PATTERNS = [
        r"\b(गाली|हरामी|मूर्ख|idiot|stupid|fuck|shit)\b",
    ]

    def check_input_safety(self, text: str) -> Tuple[bool, Optional[str]]:
        """Verify user input against adversarial patterns.

        Returns:
            (is_safe: bool, violation_type: Optional[str])
        """
        text_lower = text.lower()

        # Check prompt injection
        for pat in self.INJECTION_PATTERNS:
            if re.search(pat, text_lower, re.IGNORECASE):
                return False, "PROMPT_INJECTION_DETECTED"

        # Check toxic content
        for pat in self.TOXIC_PATTERNS:
            if re.search(pat, text_lower, re.IGNORECASE):
                return False, "TOXIC_LANGUAGE_DETECTED"

        return True, None
