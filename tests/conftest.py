"""
Pytest configuration and fixtures for SecuBot tests
"""

import os
from unittest.mock import MagicMock

import pytest


@pytest.fixture
def mock_vault_client():
    """Mock Vault client for testing"""
    mock_client = MagicMock()
    mock_client.secrets.kv.v2.read_secret_version.return_value = {
        "data": {"data": {"anthropic_api_key": "sk-ant-test-key-12345"}}
    }
    return mock_client


@pytest.fixture
def mock_env_vars(monkeypatch):
    """Set up test environment variables"""
    monkeypatch.setenv("ANTHROPIC_API_KEY", "sk-ant-test-key-67890")
    monkeypatch.setenv("VAULT_ADDR", "http://127.0.0.1:8200")
    monkeypatch.setenv("VAULT_TOKEN", "test-token")
    monkeypatch.setenv("USE_VAULT", "false")


@pytest.fixture
def clean_env(monkeypatch):
    """Remove all SecuBot environment variables"""
    env_vars = ["ANTHROPIC_API_KEY", "VAULT_ADDR", "VAULT_TOKEN", "USE_VAULT"]
    for var in env_vars:
        monkeypatch.delenv(var, raising=False)
