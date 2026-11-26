# Project Progress (PROGRESS.md)

| Phase | Description | Status | Evidence / Artifact |
|---|---|---|---|
| **Phase 0** | Repo scaffold, Docker Compose, Makefile, Traceability Matrix, CI | DONE | `REQUIREMENTS_TRACEABILITY.md`, `Makefile`, `docker-compose.yml` |
| **Phase 1** | Ingestion (M5), Vector Store (M6), Retrieval (M7), Grounded Generation (M9), 50-100 Docs, Glossary | DONE | `data/source_register.csv` (64 docs), `data/glossary.csv` (155 terms), `tests/test_m5_ingestion.py`, `tests/test_m7_retrieval.py` |
| **Phase 2** | ASR (M2), TTS (M11), VAD, Normalization, Confidence, Audio Benchmarks, Recording Protocol | DONE | `src/modules/m2_asr/`, `src/modules/m11_tts/`, `docs/RECORDING_PROTOCOL.md`, `tests/test_m2_asr.py` |
| **Phase 3** | Live Tools (M8: Agmarknet & IMD), Intent Routing & Entity Extraction (M3), Code-mixed Handling | DONE | `src/modules/m8_tools/`, `src/modules/m3_nlu/`, `data/fixtures/`, `tests/test_m8_tools.py` |
| **Phase 4** | Translation & Glossary (M4), Marathi Support, WhatsApp Webhook (M1), Web Simulator UI | DONE | `src/modules/m4_translation/`, `src/modules/m1_channel/`, `simulator/index.html`, `src/pipeline.py`, `tests/test_end_to_end_pipeline.py` |
| **Phase 5** | Confidence Gate (M10), Pesticide Safety Rule, Privacy & DPDP (M12), Evaluation (M13), Admin Console (M14) | DONE | `src/modules/m10_confidence/`, `src/modules/m12_safety/`, `src/modules/m14_admin/`, `data/eval/eval_dataset.json` (128 items), `docs/EVALUATION_REPORT.md`, `admin/public/index.html` |
| **Phase 6** | Hardening, Locust Load Test, Threshold Tuning, CI Pipeline, Complete Documentation, Smoke Tests | DONE | `locustfile.py`, `.github/workflows/ci.yml`, `docs/SUMMARY.md`, `scripts/smoke_test.py`, `tests/test_smoke.py`, `scripts/deploy_cloud.sh` |
