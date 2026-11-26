# Rural Agricultural Voice Recording & Dataset Collection Protocol (RECORDING_PROTOCOL.md)

This protocol specifies the standard operating procedure (SOP) for field teams to collect, annotate, and validate authentic farmer voice notes across rural Maharashtra (Vidarbha, Marathwada) and Madhya Pradesh (Malwa, Nimar).

---

## 1. Ethical & Legal Compliance (India DPDP Act 2023)
1. **Informed Consent**:
   - Before recording, the field facilitator must read or play the vernacular consent statement explaining:
     - Purpose: Improving agricultural voice recognition for smallholder farmers.
     - Storage: Anonymized audio stored securely on encrypted Indian cloud servers.
     - Right to withdraw: Farmer can request deletion at any time via phone number or grievance officer.
   - Farmer grants recorded verbal consent (*"मी माझी संमती देतो / मैं अपनी सहमति देता हूँ"*) or signs the physical consent register.
2. **PII Redaction**:
   - Audio notes containing Aadhaar numbers, bank account numbers, or full personal names must be scrubbed or excluded from the evaluation set.

---

## 2. Acoustic & Environmental Noise Conditions
To ensure the ASR model generalizes to real rural acoustic environments, recordings must be stratified across 4 acoustic environments:

| Condition ID | Environment | Description | Target Percentage |
|---|---|---|---|
| **ENV-1** | Quiet Indoor | Inside home, village gram panchayat office | 25% |
| **ENV-2** | Field Active | Open field with wind, birds, distant tractor/pump | 35% |
| **ENV-3** | Machinery Near | Standing 5-10 meters from running diesel engine/pump/sprayer | 20% |
| **ENV-4** | Rural Market | APMC mandi yard or village weekly bazaar (haat) | 20% |

---

## 3. Audio Recording Specifications
- **Format**: Uncompressed WAV (16,000 Hz, 16-bit, Single Channel / Mono).
- **Secondary Capture**: WhatsApp voice note format (`audio/ogg; codecs=opus`) recorded via standard WhatsApp mobile client on low-cost Android smartphones ($100-$150 tier, e.g., Redmi, Realme).
- **Microphone Distance Variations**:
  - Close: 5 cm (handset held to ear/mouth).
  - Standard: 15-20 cm (holding phone in front of face).
  - Speakerphone: 40-50 cm (resting on table or farm ledge).

---

## 4. Linguistic & Dialectal Stratification
Recordings must cover native farmers and dialectal variations:
1. **Marathi Dialects**:
   - Varhadi (Vidarbha - Akola, Amravati, Yavatmal, Nagpur).
   - Marathwada Marathi (Nanded, Parbhani, Latur, Chhatrapati Sambhajinagar).
   - Deshi / Western Maharashtra (Pune, Ahmednagar, Solapur).
   - Khandeshi (Jalgaon, Dhule).
2. **Hindi Dialects**:
   - Malwi / Nimadi (Madhya Pradesh).
   - Bundelkhandi (Central India).
   - Standard Devanagari Hindi with rural colloquial vocabulary.
3. **Code-Mixing**:
   - Natural Hinglish ("Cotton me yellow leaves aa gaye hain, spray bataiye").
   - Natural Maranglish ("Kapus var pivele pane aale aahet, konta spray karu").

---

## 5. Question Coverage Categories
1. Pest & Disease symptoms (Yellow leaves, pink bollworm, wilting, leaf curl).
2. Chemical dosage & pesticide application instructions.
3. Mandi market prices and APMC arrival volumes.
4. Local weather forecasts and rainfall probability.
5. Government welfare schemes (PM-KISAN eKYC, PMFBY insurance claims).

---

## 6. Annotation and Validation Workflow
1. **Independent Dual Transcription**:
   - First pass: Native-speaking agricultural extension worker transcribes verbatim.
   - Second pass: Senior linguist checks orthography, Devanagari Unicode normalization, and dialectal terminology.
2. **Inter-Annotator Agreement**:
   - If Word Error Rate between transcriptions > 5%, third reviewer adjudicates.
3. **Metadata Logging**:
   - Speaker ID, age group, gender, district, crop, background noise level, recording phone model.
