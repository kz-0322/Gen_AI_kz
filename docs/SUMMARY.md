# Project Summary (SUMMARY.md)

## Overview

The **Voice-First Multilingual Agricultural Assistant** delivers evidence-backed agricultural guidance, live mandi rates, and weather advisories to rural farmers in Hindi and Marathi over WhatsApp and a standalone Web Simulator.

## Architecture & Modules

All 14 technical modules (`M1`–`M14`) are implemented in `src/modules/` and orchestrated by the 11-step `AgriculturalAssistantPipeline` in `src/pipeline.py`:

1. **Channel & Speech (`M1`, `M2`, `M11`):** Audio normalization (`ogg_opus_to_wav`), VAD, ASR transcription with confidence scoring, and <30s TTS synthesis.
2. **NLU & Translation (`M3`, `M4`):** Language ID, code-mixed query rewriting, 6-intent classification, entity extraction, and 155-term agricultural glossary enforcement.
3. **Knowledge & Retrieval (`M5`, `M6`, `M7`, `M9`):** 64 vetted ICAR/SAU/KVK documents ingested with approval gating, hybrid dense + BM25 + RRF retrieval, cross-encoder reranking, and grounded generation.
4. **Live Tools & Safety (`M8`, `M10`, `M12`):** Isolated Agmarknet & IMD tools, multi-factor confidence gate, mandatory pesticide safety disclaimer, Kisan Call Centre (`1800-180-1551`) refusal fallback, PII masking, and DPDP deletion endpoint.
5. **Evaluation, Admin & Ops (`M13`, `M14`):** Automated evaluation harness (`scripts/run_eval.py`), Admin Console (`admin/public/index.html`), Docker Compose stack, CI workflow (`.github/workflows/ci.yml`), Locust load test (`locustfile.py`), and smoke tests (`scripts/smoke_test.py`).

## Verification Summary

- **Tests:** `pytest tests/ -v` passes all unit, integration, and smoke tests.
- **Linting:** `ruff check src/ tests/ scripts/` passes cleanly.
- **Evaluation:** `docs/EVALUATION_REPORT.md` records Retrieval Recall@5 at **97.22%**, Grounding Faithfulness at **92.00%**, Correct Refusal Accuracy at **92.00%**, and average end-to-end Demo Mode latency at **74.80 ms**.
