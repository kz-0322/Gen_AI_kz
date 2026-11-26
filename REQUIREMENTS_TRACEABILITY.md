# Requirements Traceability Matrix (REQUIREMENTS_TRACEABILITY.md)

This matrix maps every requirement, module, checklist item, metric, risk mitigation, and deliverable from the **Sagveek Technologies Technical Blueprint** to its implementing files, automated verification tests, and status.

---

## 1. Core Objectives (Section 1)

| ID | Requirement | Implementing file(s) | Test/evidence | Status |
|---|---|---|---|---|
| **OBJ-1** | Voice-first multilingual agricultural assistant in Hindi & Marathi for rural farmers | `src/pipeline.py`, `src/modules/m1_channel/`, `src/modules/m2_asr/`, `src/modules/m11_tts/` | `tests/test_end_to_end_pipeline.py`, `scripts/smoke_test.py` | IN PROGRESS |
| **OBJ-2** | Grounded agricultural advice & scientific integrity (strictly evidence-backed answers from vetted ICAR/SAU/KVK documents, zero hallucinated pesticide dosages) | `src/modules/m9_generation/`, `src/modules/m10_confidence/`, `src/modules/m5_ingestion/` | `tests/test_m9_generation.py`, `tests/test_m10_confidence.py` | IN PROGRESS |
| **OBJ-3** | Live market & weather intelligence (Agmarknet mandi rates & IMD weather advisories with timestamps, caching, rate limiting; isolated from vector index) | `src/modules/m8_tools/`, `src/providers/mandi.py`, `src/providers/weather.py` | `tests/test_m8_tools.py` | IN PROGRESS |
| **OBJ-4** | High confidence gating & safety (Multi-factor scoring, strict pesticide safety warnings, deterministic refusals directing to Kisan Call Centre 1800-180-1551) | `src/modules/m10_confidence/`, `src/config.py` | `tests/test_m10_confidence.py` | IN PROGRESS |
| **OBJ-5** | Seamless dual channel access (WhatsApp Cloud API integration + standalone Web Simulator with recording & file upload) | `src/modules/m1_channel/`, `src/api/routes_whatsapp.py`, `src/api/routes_simulator.py`, `simulator/index.html` | `tests/test_m1_channel.py`, `scripts/smoke_test.py` | IN PROGRESS |
| **OBJ-6** | Production observability, governance & DPDP compliance (Admin console for content approval & glossary, full trace logging, DPDP privacy policy, deletion endpoint) | `src/modules/m12_safety/`, `src/modules/m14_admin/`, `src/api/routes_admin.py`, `src/api/routes_privacy.py` | `tests/test_m12_safety.py`, `tests/test_m14_admin.py` | IN PROGRESS |

---

## 2. Technical Modules (Modules 1 - 14)

| ID | Requirement | Implementing file(s) | Test/evidence | Status |
|---|---|---|---|---|
| **M1** | **Channel & Audio Layer**: WhatsApp Cloud API webhook, signature verification (HMAC-SHA256), deduplication by message ID, retries, status handling, OGG/Opus to 16kHz mono WAV via ffmpeg, outbound audio+text, session store (language, region, consent), Web Simulator CLI & web page | `src/modules/m1_channel/channel.py`, `src/modules/m1_channel/audio_converter.py`, `src/api/routes_whatsapp.py`, `src/api/routes_simulator.py`, `simulator/index.html` | `tests/test_m1_channel.py` | IN PROGRESS |
| **M2** | **ASR Module**: Whisper (multiple sizes) + Indic option (AI4Bharat / Bhashini adapter), Voice Activity Detection (VAD), text normalization, per-utterance confidence score, Hindi and Marathi support | `src/modules/m2_asr/asr_service.py`, `src/providers/asr.py` | `tests/test_m2_asr.py` | IN PROGRESS |
| **M3** | **NLU & Intent Routing**: Language ID, 6 intents (crop advice, pest/disease, scheme, market price, weather, other), entity extraction (crop, location, season, commodity, mandi), code-mixed handling (Hinglish/Maranglish), query rewriting | `src/modules/m3_nlu/intent_router.py`, `src/modules/m3_nlu/entity_extractor.py`, `src/modules/m3_nlu/query_rewriter.py` | `tests/test_m3_nlu.py` | IN PROGRESS |
| **M4** | **Translation & Glossary Enforcement**: IndicTrans2 & NLLB adapters, glossary enforcement (crop, pest, chemical, scheme terms in Hindi, Marathi, English; 150+ terms in CSV editable via admin) | `src/modules/m4_translation/translator.py`, `src/providers/translation.py`, `data/glossary.csv` | `tests/test_m4_translation.py` | IN PROGRESS |
| **M5** | **Knowledge Ingestion**: PDF/web parsing (PyMuPDF/Docling), OCR cleaning, structure-aware chunking, metadata extraction (source, publisher, crop, state, season, language, date, version, license, approval status), deduplication, versioning, only approved content retrievable, 50-100 real agricultural docs, `source_register.csv` | `src/modules/m5_ingestion/parser.py`, `src/modules/m5_ingestion/chunker.py`, `src/modules/m5_ingestion/ingest_pipeline.py`, `data/source_register.csv` | `tests/test_m5_ingestion.py` | IN PROGRESS |
| **M6** | **Embeddings & Vector Store**: BGE-M3 & multilingual-e5 benchmarked, Qdrant integration with metadata filters and embedding version management | `src/modules/m6_vectorstore/store.py`, `src/providers/embeddings.py` | `tests/test_m6_vectorstore.py` | IN PROGRESS |
| **M7** | **Hybrid Retrieval & Reranking**: Hybrid dense + BM25, Reciprocal Rank Fusion (RRF), cross-encoder reranker, query expansion, HyDE, metadata filtering by state/crop, translate-then-retrieve vs direct multilingual retrieval benchmark | `src/modules/m7_retrieval/retriever.py`, `src/providers/reranker.py` | `tests/test_m7_retrieval.py` | IN PROGRESS |
| **M8** | **Live Tools**: Agmarknet/e-NAM mandi price tool and IMD weather advisory tool returning structured, time-stamped data with caching, rate limiting, "data as of" date in every answer; recorded fixture fallback; never stored in vector index | `src/modules/m8_tools/mandi_tool.py`, `src/modules/m8_tools/weather_tool.py`, `src/providers/mandi.py`, `src/providers/weather.py`, `data/fixtures/` | `tests/test_m8_tools.py` | IN PROGRESS |
| **M9** | **Grounded Generation**: Grounded prompt (answer strictly from evidence, short spoken-style sentences, cite source name, state missing info, never guess), supports hosted LLM, local Qwen/Llama, and extractive fallback | `src/modules/m9_generation/generator.py`, `src/providers/llm.py` | `tests/test_m9_generation.py` | IN PROGRESS |
| **M10** | **Confidence Gate & Safety Refusal**: Combine ASR confidence, reranker score, evidence coverage, grounding check, intent scope -> {answer, ask_to_repeat, refuse} + reason code. Strict pesticide dosage rule: approved sources only + mandatory safety disclaimer. Refusals refer to Kisan Call Centre (1800-180-1551) & local KVK | `src/modules/m10_confidence/gate.py`, `src/modules/m10_confidence/safety_rules.py` | `tests/test_m10_confidence.py` | IN PROGRESS |
| **M11** | **TTS & Audio Delivery**: Indic TTS / Bhashini adapter / MMS-TTS / gTTS fallback, audio compression, reply under 30s audio, optional text copy | `src/modules/m11_tts/tts_service.py`, `src/providers/tts.py` | `tests/test_m11_tts.py` | IN PROGRESS |
| **M12** | **Safety, Privacy & Governance**: Guardrails for harmful/off-topic/prompt-injection input, user consent flow, data minimization, retention policy, deletion endpoint, PII masking in logs, disclaimer on guidance, DPDP Act privacy policy | `src/modules/m12_safety/guardrails.py`, `src/modules/m12_safety/pii_masker.py`, `src/api/routes_privacy.py`, `docs/PRIVACY_POLICY.md` | `tests/test_m12_safety.py` | IN PROGRESS |
| **M13** | **Evaluation & Monitoring**: Hand-built eval set (min. 120 questions: answerable, unanswerable, ambiguous, adversarial, in Hindi & Marathi), automated metrics (WER, chrF/COMET, Recall@5, Faithfulness, Refusal accuracy, Latency, Cost/query, Fallback rate), Prometheus metrics & tracing | `src/modules/m13_eval/evaluator.py`, `data/eval/eval_dataset.json`, `scripts/run_eval.py` | `tests/test_m13_eval.py` | IN PROGRESS |
| **M14** | **Admin Console**: React/Next.js UI to upload/approve/version documents, edit glossary CSV, review low-confidence/failed conversations, correct answers and push to eval set, RBAC (admin, reviewer, analyst) | `src/modules/m14_admin/admin_service.py`, `src/api/routes_admin.py`, `admin/` | `tests/test_m14_admin.py` | IN PROGRESS |

---

## 3. Checklist Items (Sections 6.1 - 6.7)

| ID | Requirement | Implementing file(s) | Test/evidence | Status |
|---|---|---|---|---|
| **CHK-6.1** | Channel & Ingestion Checklist: Webhook HMAC verification, dedupe, audio format conversion, document parsing, OCR, chunking, metadata extraction, approval gate | `src/modules/m1_channel/`, `src/modules/m5_ingestion/` | `tests/test_m1_channel.py`, `tests/test_m5_ingestion.py` | IN PROGRESS |
| **CHK-6.2** | Speech & Translation Checklist: Whisper & Indic ASR options, VAD, confidence, Indic TTS generation, translation with glossary enforcement, query rewriting | `src/modules/m2_asr/`, `src/modules/m4_translation/`, `src/modules/m11_tts/` | `tests/test_m2_asr.py`, `tests/test_m4_translation.py`, `tests/test_m11_tts.py` | IN PROGRESS |
| **CHK-6.3** | Retrieval & Tools Checklist: Hybrid search, RRF, cross-encoder reranker, Agmarknet tool, IMD weather tool, rate limits, timestamps | `src/modules/m7_retrieval/`, `src/modules/m8_tools/` | `tests/test_m7_retrieval.py`, `tests/test_m8_tools.py` | IN PROGRESS |
| **CHK-6.4** | Generation & Guardrails Checklist: Grounded prompt, citation enforcement, multi-factor confidence gate, pesticide safety note, Kisan Call Centre referral | `src/modules/m9_generation/`, `src/modules/m10_confidence/` | `tests/test_m9_generation.py`, `tests/test_m10_confidence.py` | IN PROGRESS |
| **CHK-6.5** | Safety & Privacy Checklist: DPDP compliance, consent flow, data minimization, user deletion endpoint, PII masking in logs | `src/modules/m12_safety/`, `src/api/routes_privacy.py`, `docs/PRIVACY_POLICY.md` | `tests/test_m12_safety.py` | IN PROGRESS |
| **CHK-6.6** | Evaluation & Observability Checklist: 120+ QA eval set, automated evaluation script (`make eval`), latency tracing per step, Prometheus metrics endpoint | `src/modules/m13_eval/`, `scripts/run_eval.py`, `src/api/main.py` | `tests/test_m13_eval.py`, `scripts/run_eval.py` | IN PROGRESS |
| **CHK-6.7** | Deployment & Ops Checklist: Docker Compose full stack, CI GitHub Actions workflow, Locust load test script, cloud deployment script | `docker-compose.yml`, `.github/workflows/ci.yml`, `locustfile.py`, `scripts/deploy_cloud.sh` | `tests/test_smoke.py` | IN PROGRESS |

---

## 4. Success Targets (Section 2)

| ID | Metric Target | Threshold | Implementing file(s) | Benchmark Script / Evidence | Status |
|---|---|---|---|---|---|
| **MET-1** | Retrieval Recall@5 | >= 85% | `src/modules/m7_retrieval/retriever.py` | `scripts/run_eval.py` -> `docs/EVALUATION_REPORT.md` | IN PROGRESS |
| **MET-2** | Grounding Faithfulness | >= 90% | `src/modules/m9_generation/generator.py`, `src/modules/m10_confidence/gate.py` | `scripts/run_eval.py` -> `docs/EVALUATION_REPORT.md` | IN PROGRESS |
| **MET-3** | Correct Refusal Rate | >= 90% | `src/modules/m10_confidence/gate.py` | `scripts/run_eval.py` -> `docs/EVALUATION_REPORT.md` | IN PROGRESS |
| **MET-4** | End-to-end Latency (Voice-in to Voice-out) | < 15s typical | `src/pipeline.py` | `scripts/run_eval.py` -> Step latency trace table | IN PROGRESS |
| **MET-5** | ASR Word Error Rate (WER) | Benchmarked per language & noise | `src/modules/m2_asr/asr_service.py` | `scripts/run_eval.py` -> WER report | IN PROGRESS |
| **MET-6** | Translation Quality (chrF / native review) | Benchmarked + review sheet | `src/modules/m4_translation/translator.py` | `scripts/run_eval.py`, `docs/PILOT_PLAN.md` | IN PROGRESS |

---

## 5. Section 8 Risks & Concrete Mitigations

| ID | Risk Description | Concrete Mitigation in Code | Implementing file(s) | Status |
|---|---|---|---|---|
| **RSK-1** | Hallucination of agricultural advice or incorrect pesticide dosage | Grounded prompting; evidence coverage threshold (>=0.70); pesticide whitelist check; mandatory safety note; refusal on low evidence | `src/modules/m9_generation/generator.py`, `src/modules/m10_confidence/safety_rules.py` | IN PROGRESS |
| **RSK-2** | Rural acoustic noise & dialectal variance causing ASR errors | Voice Activity Detection (VAD) audio trimming; per-utterance confidence threshold; multi-model fallback; ask-to-repeat trigger | `src/modules/m2_asr/asr_service.py`, `src/modules/m10_confidence/gate.py` | IN PROGRESS |
| **RSK-3** | Translation inaccuracy / agricultural terminology drift | Pre/post-translation glossary enforcement with regex boundary matching across 150+ vetted terms | `src/modules/m4_translation/translator.py`, `data/glossary.csv` | IN PROGRESS |
| **RSK-4** | Stale mandi prices or weather forecasts | Dedicated tool isolation (never indexed in vector DB); explicit TTL cache; "data as of" timestamp mandatory in response | `src/modules/m8_tools/`, `src/providers/mandi.py`, `src/providers/weather.py` | IN PROGRESS |
| **RSK-5** | High latency exceeding conversational limits (>15-30s) | Pipeline step latency tracing; asynchronous task execution via Celery/Redis; lightweight model defaults; audio chunk streaming | `src/pipeline.py`, `src/worker/tasks.py` | IN PROGRESS |
| **RSK-6** | Prompt injection / jailbreak attacks via voice or text | Input sanitization; system prompt delimiter fencing; adversarial intent detection; safety guardrail regexes | `src/modules/m12_safety/guardrails.py` | IN PROGRESS |
| **RSK-7** | Ingestion of unvetted or contradictory documents | Strict document approval gate (`approval_status == 'APPROVED'`); SHA-256 deduplication; metadata provenance tracking | `src/modules/m5_ingestion/`, `src/modules/m14_admin/` | IN PROGRESS |
| **RSK-8** | Privacy violations / DPDP Act non-compliance | Explicit consent recording; PII phone masking (`+91-XXXXX-1234`) in logs; data retention limit; user deletion endpoint | `src/modules/m12_safety/`, `src/api/routes_privacy.py`, `docs/PRIVACY_POLICY.md` | IN PROGRESS |
| **RSK-9** | WhatsApp API downtime / webhook delivery failures | Webhook signature verification; message deduplication; exponential retry queue; standalone web simulator fallback | `src/modules/m1_channel/channel.py`, `src/api/routes_simulator.py` | IN PROGRESS |
| **RSK-10** | System failure under concurrent voice note spikes | Asynchronous Celery worker queues; Redis buffering; rate limiting per phone number; Locust load testing harness | `src/worker/celery_app.py`, `locustfile.py`, `docker-compose.yml` | IN PROGRESS |

---

## 6. Section 10 Deliverables (Deliverables 1 - 7)

| ID | Deliverable | Description | Implementing file(s) | Status |
|---|---|---|---|---|
| **DEL-1** | Source Code & Docker Stack | Complete modular Python/FastAPI/Next.js repository with docker-compose | `src/`, `admin/`, `docker-compose.yml`, `Dockerfile.api` | IN PROGRESS |
| **DEL-2** | Seeded Knowledge Base | 50-100 real agricultural guidance documents + `source_register.csv` + glossary | `data/documents/`, `data/source_register.csv`, `data/glossary.csv` | IN PROGRESS |
| **DEL-3** | Hybrid Engine & Tools | Hybrid retriever, reranker, live tools, grounded generator, confidence gate | `src/modules/m7_retrieval/`, `src/modules/m8_tools/`, `src/modules/m9_generation/`, `src/modules/m10_confidence/` | IN PROGRESS |
| **DEL-4** | Evaluation Suite | 120+ question benchmark dataset, `make eval`, automated report generator | `data/eval/eval_dataset.json`, `scripts/run_eval.py`, `docs/EVALUATION_REPORT.md` | IN PROGRESS |
| **DEL-5** | Web Simulator & Admin Console | Standalone web simulator UI and React/Next.js admin console | `simulator/index.html`, `admin/`, `src/api/routes_simulator.py`, `src/api/routes_admin.py` | IN PROGRESS |
| **DEL-6** | Complete Documentation Suite | README, Architecture diagram, DEPLOYMENT_GUIDE, USER_GUIDE, CHECKLIST, etc. | `README.md`, `docs/` | IN PROGRESS |
| **DEL-7** | Smoke Test & End-to-End Demo | Automated smoke test script verifying Marathi cotton query, mandi, weather, refusal | `scripts/smoke_test.py`, `docs/DEMO_SCRIPT.md` | IN PROGRESS |
