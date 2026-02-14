"""
Pytest configuration and fixtures.
"""
import pytest
import os
from pathlib import Path


@pytest.fixture
def sample_database_url():
    """Provide test database URL."""
    return "sqlite:///:memory:"


@pytest.fixture
def test_data_dir():
    """Path to test data directory."""
    return Path(__file__).parent / "fixtures"


@pytest.fixture(autouse=True)
def setup_test_env():
    """Setup test environment variables."""
    os.environ["LOG_LEVEL"] = "WARNING"
    os.environ["ALLOW_DESTRUCTIVE_QUERIES"] = "false"
    yield
    # Cleanup after test
