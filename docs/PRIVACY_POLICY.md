# Digital Personal Data Protection (DPDP) Privacy Policy (PRIVACY_POLICY.md)

> [!CAUTION]
> **LEGAL REVIEW REQUIRED**: This document is a technical implementation blueprint and draft compliance framework for the Voice-First Multilingual Agricultural Assistant. It must undergo formal review by qualified Indian legal counsel prior to commercial production deployment under the **Digital Personal Data Protection Act (DPDP Act), 2023**.

---

## 1. Scope & Objective
This Privacy Policy outlines how the **Sagveek Technologies Voice-First Multilingual Agricultural Assistant** collects, processes, stores, and protects personal and agronomic data from rural farmers across India (principally Maharashtra and Madhya Pradesh) interacting via WhatsApp Cloud API or the Web Simulator.

---

## 2. Data Fiduciary Identity & Contact
- **Data Fiduciary**: Sagveek Technologies Private Limited
- **Grievance Officer**: Data Protection Officer (DPO), Sagveek AgriTech
- **Email**: `dpo@sagveek.local`
- **Address**: Technology Park, Pune, Maharashtra 411045, India

---

## 3. Categories of Data Collected
1. **Voice Recordings & Transcripts**: Audio files of farmer voice notes, temporary 16kHz WAV conversions, and transcribed text.
2. **Metadata & Device Identifiers**: Mobile phone number (strictly hashed and masked in persistent storage), language preference (`mr` or `hi`), state/district.
3. **Agronomic Data**: Crop types, farm symptoms, mandi rate queries, and weather lookup locations.
4. **Data Excluded (Data Minimization)**: The system **never** collects, requires, or stores Aadhaar numbers, biometric data, land title documents, bank account credentials, or passwords.

---

## 4. Lawful Grounds & Purpose of Processing
Under Section 6 of the DPDP Act 2023, personal data is processed solely on the basis of **Informed, Freely Given, and Specific Consent**:
- **Purpose 1**: Providing real-time scientific crop advisory and pest management guidelines from approved ICAR / State Agricultural University documents.
- **Purpose 2**: Transcribing spoken rural voice notes in vernacular languages (Marathi, Hindi).
- **Purpose 3**: Looking up live mandi prices from Agmarknet and weather advisories from IMD.

---

## 5. Security Measures & Privacy by Design
1. **Cryptographic Hashing**: Mobile numbers are transformed into SHA-256 hashes (`phone_hash`) upon ingress.
2. **PII Masking**: All logs and operational traces replace phone numbers with masked representations (`+91-XXXXX-1234`).
3. **Data Retention & Expiry**: Audio files and chat interaction transcripts are automatically purged after **90 days** (`DATA_RETENTION_DAYS=90`).
4. **Storage Localization**: All server compute, PostgreSQL databases, and Qdrant vector indices are hosted in data centers within the territory of India.

---

## 6. Farmer Data Principal Rights (Sections 11–14, DPDP Act 2023)
Farmers (or their authorized representatives) have the right to:
1. **Right to Access & Summary**: Inquire what personal data has been processed.
2. **Right to Correction**: Update preferred language or agricultural district.
3. **Right to Erasure / Forgetting**: Demand complete, irreversible deletion of all voice notes and session history via the deletion endpoint (`DELETE /api/v1/privacy/user/{phone_hash}`).
4. **Right to Grievance Redressal**: File complaints with the Grievance Officer, with mandatory response within 7 business days.
