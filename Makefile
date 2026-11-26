.PHONY: help up down test eval seed demo deploy deploy-local deploy-cloud lint clean

VENV_ACTIVATE = . .venv/bin/activate
PYTHON = .venv/bin/python3

help:
	@echo "Voice-First Multilingual Agricultural Assistant"
	@echo "Available commands:"
	@echo "  make up           - Start full docker-compose stack"
	@echo "  make down         - Tear down docker-compose stack"
	@echo "  make test         - Run all pytest unit & integration tests"
	@echo "  make eval         - Run full evaluation harness (M13 metrics)"
	@echo "  make seed         - Ingest official agricultural documents and seed database"
	@echo "  make demo         - Start local web simulator and API in demo mode"
	@echo "  make deploy-local - Local docker-compose deployment"
	@echo "  make deploy-cloud - Run cloud deployment script"
	@echo "  make lint         - Run ruff code linter"
	@echo "  make clean        - Remove caches and temporary files"

up:
	docker compose up --build -d

down:
	docker compose down

test:
	$(PYTHON) -m pytest tests/ -v

eval:
	$(PYTHON) scripts/run_eval.py

seed:
	$(PYTHON) scripts/seed_data.py

demo:
	DEMO_MODE=true $(PYTHON) -m uvicorn src.api.main:app --host 0.0.0.0 --port 8000 --reload

deploy-local: up

deploy-cloud:
	bash scripts/deploy_cloud.sh

deploy: deploy-local

lint:
	$(PYTHON) -m ruff check src/ tests/ scripts/

clean:
	find . -type d -name "__pycache__" -exec rm -rf {} +
	find . -type d -name ".pytest_cache" -exec rm -rf {} +
	rm -rf .coverage htmlcov
