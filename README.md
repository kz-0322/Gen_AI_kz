# Voice-First Multilingual Agricultural Assistant (Sagveek)

A voice-first, grounded agricultural knowledge assistant for rural farmers in **Hindi** and **Marathi**, built around an 11-step conversational pipeline with WhatsApp Cloud API integration, Web Simulator, Admin Console, and DPDP Act compliance.

## Key Capabilities

- **Dual-Channel Access (M1):** WhatsApp Cloud API webhook (HMAC-SHA256 verification, deduplication, OGG/Opus to 16kHz mono WAV) and an interactive Web Simulator (`/simulator`).
- **Speech & Translation (M2, M4, M11):** VAD + Whisper/Indic ASR adapters, glossary-enforced Hindi/Marathi translation (155 vetted agricultural terms in `data/glossary.csv`), and <30s TTS audio synthesis.
- **NLU & Live Tools Isolation (M3, M8):** 6-intent router (`crop_advice`, `pest_disease`, `scheme`, `market_price`, `weather`, `other`), code-mixed Hinglish/Maranglish normalization, and isolated Agmarknet mandi & IMD weather tools with `data_as_of` timestamps.
- **Grounded RAG & Safety Gate (M5–M7, M9–M10):** 64 vetted ICAR/SAU/KVK documents (`data/source_register.csv`), hybrid dense + BM25 + RRF retrieval with cross-encoder reranking, mandatory pesticide safety disclaimers, and deterministic refusals referring to **Kisan Call Centre (1800-180-1551)**.
- **Governance, Eval & Admin (M12–M14):** PII masking, DPDP privacy policy & user deletion endpoint, 126-question evaluation suite (`make eval`), and Admin Console (`/admin`).

## Quick Start (Demo Mode)

```bash
# Run unit & integration tests
make test

# Run evaluation benchmark (updates docs/EVALUATION_REPORT.md)
make eval

# Run end-to-end smoke test
.venv/bin/python3 scripts/smoke_test.py

# Start local API + Web Simulator + Admin Console
make demo
```

Once running, open:
- Web Simulator: `http://localhost:8000/simulator`
- Admin Console: `http://localhost:8000/admin`
- OpenAPI Docs: `http://localhost:8000/docs`
- Prometheus Metrics: `http://localhost:8000/metrics`

## Project Documentation

- [PROGRESS.md](PROGRESS.md) — Phase-by-phase completion status
- [REQUIREMENTS_TRACEABILITY.md](REQUIREMENTS_TRACEABILITY.md) — Full blueprint-to-code traceability matrix
- [DECISIONS.md](DECISIONS.md) — Architectural & technical decision record
- [KNOWN_ISSUES.md](KNOWN_ISSUES.md) — Environment constraints & workarounds
- [docs/SUMMARY.md](docs/SUMMARY.md) — Executive project summary
- [docs/EVALUATION_REPORT.md](docs/EVALUATION_REPORT.md) — Benchmark metrics & latency breakdown
- [docs/DEPLOYMENT_GUIDE.md](docs/DEPLOYMENT_GUIDE.md) — Docker Compose & cloud deployment instructions
- [docs/USER_GUIDE.md](docs/USER_GUIDE.md) — Simulator & Admin Console usage guide
- [docs/DEMO_SCRIPT.md](docs/DEMO_SCRIPT.md) — Step-by-step live demo walkthrough
- [docs/PRIVACY_POLICY.md](docs/PRIVACY_POLICY.md) — DPDP Act 2023 privacy notice
