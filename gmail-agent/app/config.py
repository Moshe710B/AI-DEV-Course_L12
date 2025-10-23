"""Configuration management for the Gmail Assistant Agent."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

# MCP Server Configuration
MCP_SERVER_URL = os.getenv("MCP_SERVER_URL", "http://localhost:8000")
MCP_TIMEOUT = int(os.getenv("MCP_TIMEOUT", "30"))
MCP_MAX_RETRIES = 2
MCP_RETRY_DELAY = 1  # seconds

# Google Generative AI Configuration
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY", "")

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = os.getenv("LOG_FILE", str(BASE_DIR / "logs" / "agent.log"))

# Display Configuration
MAX_RESULTS_DISPLAY = 25
TABLE_MAX_WIDTH = 120
SNIPPET_MAX_LENGTH = 100

# Query Defaults
DEFAULT_MAX_RESULTS = 50
DEFAULT_DATE_RANGE_DAYS = 7

def validate_config():
    """Validate that required configuration is present."""
    errors = []

    if not MCP_SERVER_URL:
        errors.append("MCP_SERVER_URL is not configured")

    if MCP_TIMEOUT <= 0:
        errors.append("MCP_TIMEOUT must be a positive integer")

    # Note: GOOGLE_API_KEY is optional for basic functionality
    # but will be needed for advanced NLP features

    if errors:
        raise ValueError(f"Configuration errors: {', '.join(errors)}")

    return True
