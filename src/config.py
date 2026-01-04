"""
Configuration module for SecuBot
Handles environment variables and application settings securely
"""

import os
from typing import Optional
from dotenv import load_dotenv
import structlog

# Configure structured logging
logger = structlog.get_logger()

# Load environment variables from .env file
load_dotenv()


class Config:
    """Application configuration class"""

    def __init__(self):
        """Initialize configuration and validate required settings"""
        self.anthropic_api_key = self._get_required_env("ANTHROPIC_API_KEY")
        self.debug_mode = self._get_env_bool("DEBUG_MODE", False)
        self.log_level = os.getenv("LOG_LEVEL", "INFO")

        # Model configuration
        self.claude_model = os.getenv("CLAUDE_MODEL", "claude-sonnet-4-20250514")
        self.max_tokens = int(os.getenv("MAX_TOKENS", "4096"))
        self.temperature = float(os.getenv("TEMPERATURE", "0.7"))

        # Security settings
        self.rate_limit_requests = int(os.getenv("RATE_LIMIT_REQUESTS", "100"))
        self.rate_limit_period = int(os.getenv("RATE_LIMIT_PERIOD", "3600"))

        self._validate_config()
        logger.info("Configuration loaded successfully", model=self.claude_model)

    def _get_required_env(self, key: str) -> str:
        """Get required environment variable or raise error"""
        value = os.getenv(key)
        if not value:
            error_msg = f"Missing required environment variable: {key}"
            logger.error(error_msg)
            raise ValueError(error_msg)
        return value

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
            "claude-haiku-4-20250514"
        ]
        if self.claude_model not in valid_models:
            logger.warning(
                "Unrecognized model name",
                model=self.claude_model,
                valid_models=valid_models
            )

        # Validate numeric ranges
        if not 1 <= self.max_tokens <= 200000:
            raise ValueError("max_tokens must be between 1 and 200000")

        if not 0.0 <= self.temperature <= 1.0:
            raise ValueError("temperature must be between 0.0 and 1.0")

        logger.debug("Configuration validation passed")

    def get_api_key(self) -> str:
        """Safely return API key (use this instead of direct access)"""
        return self.anthropic_api_key

    def __repr__(self) -> str:
        """String representation (hides sensitive data)"""
        return (
            f"Config(model={self.claude_model}, "
            f"max_tokens={self.max_tokens}, "
            f"temperature={self.temperature}, "
            f"debug={self.debug_mode})"
        )


# Global config instance
config = Config()
