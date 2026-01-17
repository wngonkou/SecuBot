"""
Tests for configuration management
"""

import os
import sys
from unittest.mock import MagicMock, patch

import pytest

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from config import Config


class TestConfig:
    """Test suite for Config class"""

    def test_config_initialization_with_env(self, mock_env_vars):
        """Test Config initialization with environment variables"""
        with patch("config.get_vault_manager", return_value=None):
            with patch(
                "config.get_secret_or_env", return_value="sk-ant-test-key-12345"
            ):
                config = Config()
                assert config.anthropic_api_key is not None
                assert config.anthropic_api_key == "sk-ant-test-key-12345"
                assert config.claude_model == "claude-sonnet-4-20250514"

    def test_config_missing_api_key(self, clean_env):
        """Test Config raises error when API key is missing"""
        with patch("config.get_vault_manager", return_value=None):
            with patch("config.get_secret_or_env", return_value=None):
                with pytest.raises(ValueError, match="Missing API key"):
                    Config()

    def test_config_with_vault(self, mock_vault_client, mock_env_vars, monkeypatch):
        """Test Config retrieves API key from Vault"""
        monkeypatch.setenv("USE_VAULT", "true")

        with patch("config.get_vault_manager", return_value=mock_vault_client):
            with patch("config.get_secret_or_env", return_value="sk-ant-vault-key"):
                config = Config()
                assert config.anthropic_api_key == "sk-ant-vault-key"
                assert config.use_vault is True

    def test_config_vault_fallback_to_env(self, mock_env_vars):
        """Test Config falls back to env when Vault fails"""
        with patch("config.get_vault_manager", return_value=None):
            with patch("config.get_secret_or_env", return_value="sk-ant-env-key"):
                config = Config()
                assert config.anthropic_api_key == "sk-ant-env-key"

    def test_config_custom_model(self, mock_env_vars, monkeypatch):
        """Test Config with custom model"""
        monkeypatch.setenv("CLAUDE_MODEL", "claude-opus-4-20250514")

        with patch("config.get_vault_manager", return_value=None):
            with patch("config.get_secret_or_env", return_value="sk-ant-test-key"):
                config = Config()
                assert config.claude_model == "claude-opus-4-20250514"

    def test_config_debug_mode(self, mock_env_vars, monkeypatch):
        """Test Config with debug mode enabled"""
        monkeypatch.setenv("DEBUG_MODE", "true")

        with patch("config.get_vault_manager", return_value=None):
            with patch("config.get_secret_or_env", return_value="sk-ant-test-key"):
                config = Config()
                assert config.debug_mode is True

    def test_config_max_tokens(self, mock_env_vars, monkeypatch):
        """Test Config with custom max_tokens"""
        monkeypatch.setenv("MAX_TOKENS", "8192")

        with patch("config.get_vault_manager", return_value=None):
            with patch("config.get_secret_or_env", return_value="sk-ant-test-key"):
                config = Config()
                assert config.max_tokens == 8192

    def test_config_temperature(self, mock_env_vars, monkeypatch):
        """Test Config with custom temperature"""
        monkeypatch.setenv("TEMPERATURE", "0.5")

        with patch("config.get_vault_manager", return_value=None):
            with patch("config.get_secret_or_env", return_value="sk-ant-test-key"):
                config = Config()
                assert config.temperature == 0.5

    def test_config_validation_max_tokens_too_high(self, mock_env_vars, monkeypatch):
        """Test Config validation fails for max_tokens > 200000"""
        monkeypatch.setenv("MAX_TOKENS", "300000")

        with patch("config.get_vault_manager", return_value=None):
            with patch("config.get_secret_or_env", return_value="sk-ant-test-key"):
                with pytest.raises(ValueError, match="max_tokens must be between"):
                    Config()

    def test_config_validation_max_tokens_too_low(self, mock_env_vars, monkeypatch):
        """Test Config validation fails for max_tokens < 1"""
        monkeypatch.setenv("MAX_TOKENS", "0")

        with patch("config.get_vault_manager", return_value=None):
            with patch("config.get_secret_or_env", return_value="sk-ant-test-key"):
                with pytest.raises(ValueError, match="max_tokens must be between"):
                    Config()

    def test_config_validation_temperature_too_high(self, mock_env_vars, monkeypatch):
        """Test Config validation fails for temperature > 1.0"""
        monkeypatch.setenv("TEMPERATURE", "1.5")

        with patch("config.get_vault_manager", return_value=None):
            with patch("config.get_secret_or_env", return_value="sk-ant-test-key"):
                with pytest.raises(ValueError, match="temperature must be between"):
                    Config()

    def test_config_validation_temperature_negative(self, mock_env_vars, monkeypatch):
        """Test Config validation fails for negative temperature"""
        monkeypatch.setenv("TEMPERATURE", "-0.1")

        with patch("config.get_vault_manager", return_value=None):
            with patch("config.get_secret_or_env", return_value="sk-ant-test-key"):
                with pytest.raises(ValueError, match="temperature must be between"):
                    Config()

    def test_config_get_api_key_method(self, mock_env_vars):
        """Test get_api_key() method returns API key"""
        with patch("config.get_vault_manager", return_value=None):
            with patch("config.get_secret_or_env", return_value="sk-ant-test-key"):
                config = Config()
                assert config.get_api_key() == "sk-ant-test-key"

    def test_config_get_vault_status_disabled(self, mock_env_vars):
        """Test get_vault_status() when Vault is disabled"""
        with patch("config.get_vault_manager", return_value=None):
            with patch("config.get_secret_or_env", return_value="sk-ant-test-key"):
                config = Config()
                status = config.get_vault_status()
                assert status["status"] == "disabled"
                assert status["use_vault"] is False

    def test_config_get_vault_status_enabled(
        self, mock_vault_client, mock_env_vars, monkeypatch
    ):
        """Test get_vault_status() when Vault is enabled"""
        monkeypatch.setenv("USE_VAULT", "true")

        mock_vault_client.health_check.return_value = {
            "status": "healthy",
            "use_vault": True,
        }

        with patch("config.get_vault_manager", return_value=mock_vault_client):
            with patch("config.get_secret_or_env", return_value="sk-ant-test-key"):
                config = Config()
                status = config.get_vault_status()
                assert status["status"] == "healthy"

    def test_config_repr(self, mock_env_vars):
        """Test __repr__ method doesn't expose API key"""
        with patch("config.get_vault_manager", return_value=None):
            with patch("config.get_secret_or_env", return_value="sk-ant-test-key"):
                config = Config()
                repr_str = repr(config)
                assert "sk-ant-test-key" not in repr_str
                assert "claude-sonnet-4-20250514" in repr_str
                assert "4096" in repr_str

    def test_config_rate_limits(self, mock_env_vars, monkeypatch):
        """Test rate limit configuration"""
        monkeypatch.setenv("RATE_LIMIT_REQUESTS", "200")
        monkeypatch.setenv("RATE_LIMIT_PERIOD", "7200")

        with patch("config.get_vault_manager", return_value=None):
            with patch("config.get_secret_or_env", return_value="sk-ant-test-key"):
                config = Config()
                assert config.rate_limit_requests == 200
                assert config.rate_limit_period == 7200

    def test_config_log_level(self, mock_env_vars, monkeypatch):
        """Test log level configuration"""
        monkeypatch.setenv("LOG_LEVEL", "DEBUG")

        with patch("config.get_vault_manager", return_value=None):
            with patch("config.get_secret_or_env", return_value="sk-ant-test-key"):
                config = Config()
                assert config.log_level == "DEBUG"

    def test_config_vault_addr(self, mock_env_vars, monkeypatch):
        """Test Vault address configuration"""
        monkeypatch.setenv("VAULT_ADDR", "http://vault.example.com:8200")

        with patch("config.get_vault_manager", return_value=None):
            with patch("config.get_secret_or_env", return_value="sk-ant-test-key"):
                config = Config()
                assert config.vault_addr == "http://vault.example.com:8200"

    def test_config_get_env_bool_variations(self, mock_env_vars, monkeypatch):
        """Test _get_env_bool with different true values"""
        test_cases = [
            ("true", True),
            ("True", True),
            ("TRUE", True),
            ("1", True),
            ("yes", True),
            ("on", True),
            ("false", False),
            ("0", False),
            ("no", False),
            ("off", False),
        ]

        for value, expected in test_cases:
            monkeypatch.setenv("DEBUG_MODE", value)
            with patch("config.get_vault_manager", return_value=None):
                with patch("config.get_secret_or_env", return_value="sk-ant-test-key"):
                    config = Config()
                    assert config.debug_mode is expected, f"Failed for value: {value}"
