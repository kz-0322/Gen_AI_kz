# Deployment Guide (DEPLOYMENT_GUIDE.md)

## 1. Local Demo Mode (Zero External Dependencies)

```bash
make test
make eval
make demo
```

The API listens on `http://localhost:8000` with `DEMO_MODE=true`.

## 2. Docker Compose Stack

1. Copy environment configuration:
   ```bash
   cp .env.example .env
   ```
2. Update `.env` with production credentials (`WHATSAPP_APP_SECRET`, `WHATSAPP_ACCESS_TOKEN`, `OPENAI_API_KEY`, etc.) and set `DEMO_MODE=false` if using live providers.
3. Build and start services:
   ```bash
   make deploy-local
   # or
   bash scripts/deploy_cloud.sh
   ```
4. Verify health and readiness:
   ```bash
   curl -fsS http://localhost:8000/api/v1/health
   curl -fsS http://localhost:8000/api/v1/ready
   ```
5. Tear down:
   ```bash
   make down
   ```

## 3. Load Testing (Locust)

With the API running on port `8000`:

```bash
.venv/bin/locust -f locustfile.py --host=http://localhost:8000 --headless -u 20 -r 5 -t 30s
```
