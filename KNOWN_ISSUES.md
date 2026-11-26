# Known Issues & Workarounds (KNOWN_ISSUES.md)

This log documents environmental constraints, package incompatibilities, and fallback workarounds encountered during development and evaluation.

---

## 1. Python 3.14 Host Environment & Native Dependency Constraints
- **Issue**: Standard PyTorch / faster-whisper / transformers wheels may not provide pre-compiled binary packages for Python 3.14 on macOS ARM64 without compiler toolchain builds.
- **Mitigation**: Demo Mode and Mock/Extractive providers run with zero binary dependencies on Python 3.14. Production Docker images are pinned strictly to `python:3.11-slim` where pre-compiled wheels for faster-whisper, PyTorch, and Qdrant are fully certified.

## 2. Docker / FFmpeg Permissions in Sandboxed Local Shell
- **Issue**: Standard developer sandboxes may restrict executing native binaries outside the workspace without explicit user escalation.
- **Mitigation**:
  1. Audio conversion includes a pure-Python WAV header parser and synthesizer so automated test suites can execute without system ffmpeg.
  2. Vector storage includes an in-memory/SQLite vector fallback engine that provides identical payload filtering and cosine similarity semantics when Qdrant container is not reachable.

## 3. WhatsApp Cloud API Webhook Verification
- **Issue**: Local testing of WhatsApp Cloud API webhooks requires a public HTTPS URL (via ngrok/Cloudflare Tunnel) and Meta developer verification.
- **Mitigation**: Built-in interactive Web Simulator (`simulator/index.html` and `/api/v1/simulator`) simulates WhatsApp voice notes, delivery statuses, deduplication, and HMAC-SHA256 signature verification locally.
