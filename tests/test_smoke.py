"""Pytest wrapper for Phase 6 smoke tests (CHK-6.7)."""

from scripts.smoke_test import run_smoke_tests


def test_smoke_suite():
    """Verify full stack health, UI routes, and key end-to-end flows."""
    run_smoke_tests()
