"""Configuration management for MCP Server."""

import os
from pathlib import Path
from dotenv import load_dotenv

# Load environment variables from .env file
load_dotenv()

# Base directory
BASE_DIR = Path(__file__).resolve().parent.parent

# Server Configuration
SERVER_HOST = os.getenv("SERVER_HOST", "127.0.0.1")
SERVER_PORT = int(os.getenv("SERVER_PORT", "8000"))
SERVER_RELOAD = os.getenv("SERVER_RELOAD", "false").lower() == "true"

# Credential Paths
OAUTH2_CREDENTIALS_PATH = os.getenv(
    "OAUTH2_CREDENTIALS_PATH",
    str(BASE_DIR / "Pri" / "client_secret_*.json")
)
TOKEN_STORAGE_PATH = os.getenv(
    "TOKEN_STORAGE_PATH",
    str(BASE_DIR / "Pri" / "token.json")
)

# Gmail API Settings
GMAIL_MAX_RESULTS = int(os.getenv("GMAIL_MAX_RESULTS", "100"))
GMAIL_TIMEOUT_SECONDS = int(os.getenv("GMAIL_TIMEOUT_SECONDS", "30"))

# OAuth2 Scopes
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly'
]

# Logging Configuration
LOG_LEVEL = os.getenv("LOG_LEVEL", "INFO")
LOG_FILE = os.getenv("LOG_FILE", str(BASE_DIR / "logs" / "mcp_server.log"))

# OAuth2 Settings
OAUTH_REDIRECT_URI = "http://localhost:8000/auth/callback"

def validate_config():
    """Validate that required configuration is present."""
    errors = []

    # Check credential path directory exists
    cred_dir = Path(OAUTH2_CREDENTIALS_PATH).parent
    if not cred_dir.exists():
        errors.append(f"Credentials directory does not exist: {cred_dir}")

    if errors:
        raise ValueError(f"Configuration errors: {', '.join(errors)}")

    return True
