"""Pytest configuration and test fixtures."""

import os

import pytest
from fastapi.testclient import TestClient

# Ensure test settings
os.environ["APP_ENV"] = "testing"
os.environ["DEMO_MODE"] = "true"
os.environ["DATABASE_URL"] = "sqlite:///:memory:"

from src.api.main import app
from src.config import get_settings


@pytest.fixture(scope="session")
def client():
    """Create a FastAPI test client."""
    with TestClient(app) as test_client:
        yield test_client


@pytest.fixture(scope="session")
def test_settings():
    """Retrieve test settings."""
    return get_settings()
