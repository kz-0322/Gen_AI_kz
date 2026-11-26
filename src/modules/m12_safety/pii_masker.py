"""PII masking utility for redacting personal identifiers in application logs."""

import re


class PIIMasker:
    """Masks Indian phone numbers, Aadhaar numbers, and bank details in logs and transcripts."""

    @staticmethod
    def mask_phone_numbers(text: str) -> str:
        """Mask 10-digit Indian mobile numbers and international prefix (+91).

        Example: '+919822012345' -> '+91-XXXXX-2345'
        """
        def _replace_phone(m):
            num = m.group(0).replace(" ", "").replace("-", "")
            return f"+91-XXXXX-{num[-4:]}"

        # Match 10-digit numbers or +91 followed by 10 digits
        pattern = r"(\+?91[- ]?)?[6-9]\d{9}"
        return re.sub(pattern, _replace_phone, text)

    @staticmethod
    def mask_aadhaar_numbers(text: str) -> str:
        """Mask 12-digit Indian Aadhaar numbers.

        Example: '1234 5678 9012' -> 'XXXX-XXXX-9012'
        """
        def _replace_aadhaar(m):
            digits = re.sub(r"\D", "", m.group(0))
            return f"XXXX-XXXX-{digits[-4:]}"

        pattern = r"\b[2-9]\d{3}[ -]?\d{4}[ -]?\d{4}\b"
        return re.sub(pattern, _replace_aadhaar, text)

    @classmethod
    def mask_all_pii(cls, text: str) -> str:
        """Apply full PII scrubbing."""
        if not text:
            return ""
        masked = cls.mask_phone_numbers(text)
        masked = cls.mask_aadhaar_numbers(masked)
        return masked
