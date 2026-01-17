"""
Configuration module for SecuBot
Handles environment variables and application settings securely
Supports HashiCorp Vault for secrets management
"""

import os
from typing import Optional

import structlog
from dotenv import load_dotenv

from vault_manager import get_secret_or_env, get_vault_manager

# Configure structured logging
logger = structlog.get_logger()

# Load environment variables from .env file
load_dotenv()


class Config:
    """Application configuration class with Vault integration"""

    def __init__(self):
        """Initialize configuration and validate required settings"""
        # Check if Vault is enabled
        self.use_vault = self._get_env_bool("USE_VAULT", False)

        # Get API key from Vault or environment
        self.anthropic_api_key = self._get_api_key()

        self.debug_mode = self._get_env_bool("DEBUG_MODE", False)
        self.log_level = os.getenv("LOG_LEVEL", "INFO")

        # Model configuration
        self.claude_model = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-20250514")
        self.max_tokens = int(os.getenv("MAX_TOKENS", "4096"))
        self.temperature = float(os.getenv("TEMPERATURE", "0.7"))

        # Security settings
        self.rate_limit_requests = int(os.getenv("RATE_LIMIT_REQUESTS", "100"))
        self.rate_limit_period = int(os.getenv("RATE_LIMIT_PERIOD", "3600"))

        # Vault settings
        self.vault_addr = os.getenv("VAULT_ADDR", "http://127.0.0.1:8200")

        self._validate_config()
        self._log_config_source()

    def _get_api_key(self) -> str:
        """
        Get API key from Vault (priority) or environment variable (fallback)

        Returns:
            The Anthropic API key

        Raises:
            ValueError: If no API key is found
        """
        api_key = get_secret_or_env(
            vault_path="secubot/api-keys",
            vault_key="anthropic_api_key",
            env_var="ANTHROPIC_API_KEY",
        )

        if not api_key:
            error_msg = "Missing API key: not found in Vault or environment"
            logger.error(error_msg)
            raise ValueError(error_msg)

        return api_key

    def _get_env_bool(self, key: str, default: bool = False) -> bool:
        """Get boolean environment variable"""
        value = os.getenv(key, str(default)).lower()
        return value in ("true", "1", "yes", "on")

    def _validate_config(self):
        """Validate configuration values"""
        # Validate API key format
        if not self.anthropic_api_key.startswith("sk-ant-"):
            logger.warning("API key format may be incorrect")

        # Validate model name
        valid_models = [
            "claude-sonnet-4-20250514",
            "claude-opus-4-20250514",
            "claude-haiku-4-20250514",
        ]
        if self.claude_model not in valid_models:
            logger.warning(
                "Unrecognized model name",
                model=self.claude_model,
                valid_models=valid_models,
            )

        # Validate numeric ranges
        if not 1 <= self.max_tokens <= 200000:
            raise ValueError("max_tokens must be between 1 and 200000")

        if not 0.0 <= self.temperature <= 1.0:
            raise ValueError("temperature must be between 0.0 and 1.0")

        logger.debug("Configuration validation passed")

    def _log_config_source(self):
        """Log configuration source information"""
        vault_manager = get_vault_manager()
        if vault_manager and vault_manager.is_connected():
            logger.info(
                "Configuration loaded successfully",
                model=self.claude_model,
                secrets_source="vault",
                vault_addr=self.vault_addr,
            )
        else:
            logger.info(
                "Configuration loaded successfully",
                model=self.claude_model,
                secrets_source="environment",
            )

    def get_api_key(self) -> str:
        """Safely return API key (use this instead of direct access)"""
        return self.anthropic_api_key

    def get_vault_status(self) -> dict:
        """Get Vault connection status"""
        vault_manager = get_vault_manager()
        if vault_manager:
            return vault_manager.health_check()
        return {"status": "disabled", "use_vault": False}

    def __repr__(self) -> str:
        """String representation (hides sensitive data)"""
        return (
            f"Config(model={self.claude_model}, "
            f"max_tokens={self.max_tokens}, "
            f"temperature={self.temperature}, "
            f"debug={self.debug_mode}, "
            f"use_vault={self.use_vault})"
        )


# Global config instance
config = Config()
