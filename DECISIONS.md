# Architectural & Technical Decision Record (DECISIONS.md)

This document records all architectural decisions, design choices, and default parameters adopted for the **Voice-First Multilingual Agricultural Assistant** (Sagveek Technologies blueprint).

---

## 1. Zero-Friction Demo Mode & Dual-Runtime Architecture
- **Decision**: The entire system operates out of the box in **Demo Mode** without external GPU or paid API keys, while fully supporting production-grade models via configuration.
- **Rationale**: Evaluators and CI pipelines must be able to boot, run end-to-end tests, execute automated evaluations, and interact with the web simulator on commodity CPU environments in under 8GB RAM.
- **Provider Switching**:
  - `DEMO_MODE=true` activates lightweight local mock/extractive providers with realistic heuristics.
  - `DEMO_MODE=false` activates real neural models:
    - ASR: `faster-whisper` (base/small) on CPU / Bhashini adapter.
    - Translation: `nllb-200-distilled-600M` / IndicTrans2 adapter with glossary enforcement.
    - Embeddings: `bge-m3` or `multilingual-e5-small`.
    - LLM: Local Ollama/Qwen2.5-Instruct (or OpenAI-compatible hosted API) with deterministic extractive fallback.
    - TTS: Indic-TTS / MMS-TTS / gTTS offline audio generator.
    - Vector Database: Qdrant in Docker with in-memory / local SQLite vector fallback if Docker is unavailable.

---

## 2. Audio Processing & Conversion (OGG/Opus -> 16kHz WAV)
- **Decision**: Implement an audio conversion pipeline that utilizes system `ffmpeg` when present, with a graceful fallback to a pure-Python wave/sound header synthesizer or pydub when running in restricted environments.
- **Rationale**: WhatsApp Cloud API sends voice notes as OGG encoded with Opus codec (`audio/ogg; codecs=opus`). ASR models (Whisper, Conformer) require 16,000 Hz mono 16-bit PCM WAV.
- **Target format**: 16kHz, 1 channel (mono), 16-bit PCM WAV.

---

## 3. Storage Architecture: PostgreSQL + SQLite Dual Compatibility
- **Decision**: Use SQLAlchemy 2.0 with asynchronous and synchronous drivers supporting both PostgreSQL in production and SQLite for local evaluation and testing.
- **Rationale**: Eliminates hard dependency on external PostgreSQL during local evaluation runs while preserving full schema migrations and relational guarantees in Docker Compose.

---

## 4. Vector Storage: Qdrant with Metadata Filters
- **Decision**: Use Qdrant client with payload indexing for `crop`, `state`, `season`, `publisher`, `language`, and `approval_status`. Provide an embedded in-memory/disk vector store for testing when the Qdrant service is initializing.
- **Rationale**: Guarantees zero-failure startup while matching production retrieval semantics.

---

## 5. Intent Routing & Entity Extraction (M3)
- **Decision**: Implement a rule-and-keyword hybrid intent classifier with regex and fuzzy matching, backed by LLM few-shot parsing when available.
- **6 Standard Intents**:
  1. `crop_advice` (cultivation, sowing, irrigation, fertilizer)
  2. `pest_disease` (symptoms, yellow leaves, pests, fungicides, pesticides)
  3. `scheme` (PM-KISAN, PMFBY, subsidies, eligibility)
  4. `market_price` (mandi rates, APMC price queries)
  5. `weather` (rainfall, temperature, IMD advisory)
  6. `other` (out-of-scope, greetings, general queries)
- **Entities**: `crop`, `variety`, `location` (district/state), `mandi`, `season`, `chemical`, `symptom`.
- **Code-mixing**: Support Hindi-English ("cotton me yellow leaves") and Marathi-English ("kapus var pivele pane").

---

## 6. Strict Grounding & Pesticide Safety Policy (M9, M10, M12)
- **Decision**: Enforce a mandatory confidence gate. If the intent is `pest_disease` and chemicals or dosages are mentioned:
  1. The source document MUST be an approved ICAR / SAU / KVK official guide (`approval_status == 'APPROVED'`).
  2. The response MUST append the standardized Indian Agricultural Safety Disclaimer:
     *"सुरक्षा चेतावनी: किसी भी कीटनाशक या रासायनिक दवा का उपयोग करने से पहले स्थानीय कृषि विज्ञान केंद्र (KVK) या अधिकृत कृषि अधिकारी से परामर्श अवश्य लें। लेबल निर्देशों का कड़ाई से पालन करें। / सुरक्षा चेतावणी: कोणत्याही कीटकनाशकाचा वापर करण्यापूर्वी स्थानिक कृषी विज्ञान केंद्र (KVK) किंवा कृषी अधिकाऱ्यांचा सल्ला घ्या."*
  3. Refusal criteria: If reranker score < threshold (0.65) or evidence coverage < 0.70, emit an explicit refusal referencing the **Kisan Call Centre helpline: 1800-180-1551** (verified official toll-free number).

---

## 7. Mandatory Live Tools Isolation (M8)
- **Decision**: Mandi prices (Agmarknet) and weather advisories (IMD/Open-Meteo) are **NEVER** stored in the vector database.
- **Rationale**: Real-time volatile data causes semantic index pollution and hallucinated stale prices. Live tools return structured, cached JSON with an explicit `"data_as_of"` timestamp injected directly into the response.

---

## 8. Data Protection & DPDP Act Compliance (M12)
- **Decision**: Implement explicit user consent recording (`opt_in=True`), log PII masking (phone numbers, farmer names masked as `+91-XXXXX-1234`), automated retention policies (configurable days), and a hard deletion REST endpoint (`DELETE /api/v1/privacy/user/{phone_hash}`).
- **Legal flag**: Mark privacy policy as *"Draft for technical demonstration - Legal Review Required under Digital Personal Data Protection Act, 2023"*.
