"""
Tests for Vault manager
"""

import os
import sys
from unittest.mock import MagicMock, patch

import pytest

# Add src to path for imports
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "..", "src"))

from vault_manager import VaultManager, get_secret_or_env, get_vault_manager


class TestVaultManager:
    """Test suite for VaultManager class"""

    def test_vault_manager_initialization(self, mock_env_vars):
        """Test VaultManager initialization"""
        with patch("hvac.Client") as mock_hvac:
            mock_hvac.return_value.is_authenticated.return_value = True
            vm = VaultManager()
            assert vm.client is not None
            assert vm.mount_point == "secret"

    def test_vault_manager_not_authenticated(self, mock_env_vars):
        """Test VaultManager logs warning when not authenticated"""
        with patch("hvac.Client") as mock_hvac:
            mock_hvac.return_value.is_authenticated.return_value = False
            # VaultManager doesn't raise, just logs warning
            vm = VaultManager()
            assert vm.client is not None

    def test_get_secret(self, mock_vault_client, mock_env_vars):
        """Test get_secret method"""
        with patch("hvac.Client", return_value=mock_vault_client):
            mock_vault_client.is_authenticated.return_value = True
            vm = VaultManager()

            secret = vm.get_secret("secubot/api-keys", "anthropic_api_key")
            assert secret == "sk-ant-test-key-12345"

    def test_get_secret_full_data(self, mock_vault_client, mock_env_vars):
        """Test get_secret returns full data when key not specified"""
        with patch("hvac.Client", return_value=mock_vault_client):
            mock_vault_client.is_authenticated.return_value = True
            vm = VaultManager()

            data = vm.get_secret("secubot/api-keys")
            assert "anthropic_api_key" in data

    def test_get_api_key(self, mock_vault_client, mock_env_vars):
        """Test get_api_key convenience method"""
        with patch("hvac.Client", return_value=mock_vault_client):
            mock_vault_client.is_authenticated.return_value = True
            vm = VaultManager()

            api_key = vm.get_api_key()
            assert api_key == "sk-ant-test-key-12345"

    def test_health_check(self, mock_vault_client, mock_env_vars):
        """Test health_check method"""
        with patch("hvac.Client", return_value=mock_vault_client):
            mock_vault_client.is_authenticated.return_value = True

            vm = VaultManager()
            health = vm.health_check()
            # Check that health_check returns a dict with expected keys
            assert "status" in health
            assert "vault_addr" in health
            assert "authenticated" in health
            assert health["authenticated"] is True


class TestVaultHelpers:
    """Test suite for Vault helper functions"""

    def test_get_vault_manager_enabled(self, mock_env_vars, monkeypatch):
        """Test get_vault_manager when Vault is enabled"""
        monkeypatch.setenv("USE_VAULT", "true")

        with patch("vault_manager.VaultManager") as mock_vm:
            mock_vm.return_value = MagicMock()
            manager = get_vault_manager()
            assert manager is not None

    def test_get_vault_manager_disabled(self, mock_env_vars):
        """Test get_vault_manager when Vault is disabled"""
        manager = get_vault_manager()
        assert manager is None

    def test_get_secret_or_env_from_vault(
        self, mock_vault_client, mock_env_vars, monkeypatch
    ):
        """Test get_secret_or_env retrieves from Vault"""
        monkeypatch.setenv("USE_VAULT", "true")

        with patch("vault_manager.get_vault_manager", return_value=mock_vault_client):
            mock_vault_client.get_secret.return_value = "vault-secret-value"

            value = get_secret_or_env(
                vault_path="secubot/api-keys", vault_key="test_key", env_var="TEST_VAR"
            )
            assert value == "vault-secret-value"

    def test_get_secret_or_env_fallback_to_env(self, mock_env_vars, monkeypatch):
        """Test get_secret_or_env falls back to environment variable"""
        monkeypatch.setenv("TEST_VAR", "env-value")

        mock_vault = MagicMock()
        mock_vault.get_secret.return_value = (
            None  # Vault returns None instead of raising
        )

        with patch("vault_manager.get_vault_manager", return_value=mock_vault):
            value = get_secret_or_env(
                vault_path="secubot/api-keys", vault_key="test_key", env_var="TEST_VAR"
            )
            assert value == "env-value"

    def test_get_secret_or_env_default_value(self, clean_env):
        """Test get_secret_or_env returns default when both fail"""
        with patch("vault_manager.get_vault_manager", return_value=None):
            value = get_secret_or_env(
                vault_path="secubot/api-keys",
                vault_key="test_key",
                env_var="MISSING_VAR",
                default="default-value",
            )
            assert value == "default-value"

    def test_get_secret_or_env_no_default_returns_none(self, clean_env):
        """Test get_secret_or_env returns None when no default and all fail"""
        with patch("vault_manager.get_vault_manager", return_value=None):
            value = get_secret_or_env(
                vault_path="secubot/api-keys",
                vault_key="test_key",
                env_var="MISSING_VAR",
            )
            assert value is None
