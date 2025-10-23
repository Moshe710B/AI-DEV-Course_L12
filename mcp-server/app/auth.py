"""OAuth2 authentication handler for Gmail API."""

import os
import json
import logging
from pathlib import Path
from typing import Optional
from glob import glob

from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import Flow, InstalledAppFlow

from app.config import (
    OAUTH2_CREDENTIALS_PATH,
    TOKEN_STORAGE_PATH,
    SCOPES,
    OAUTH_REDIRECT_URI
)

logger = logging.getLogger(__name__)


class AuthenticationError(Exception):
    """Raised when authentication fails."""
    pass


class OAuth2Handler:
    """Handles OAuth2 authentication flow for Gmail API."""

    def __init__(self):
        """Initialize OAuth2 handler."""
        self.credentials: Optional[Credentials] = None
        self.flow: Optional[Flow] = None

    def get_credentials(self) -> Optional[Credentials]:
        """Get valid credentials, refreshing if necessary.

        Returns:
            Valid Credentials object or None if not authenticated

        Raises:
            AuthenticationError: If credentials cannot be obtained
        """
        # Check if we have stored credentials
        token_path = Path(TOKEN_STORAGE_PATH)
        if token_path.exists():
            try:
                self.credentials = Credentials.from_authorized_user_file(
                    str(token_path),
                    SCOPES
                )
                logger.info("Loaded credentials from token file")
            except Exception as e:
                logger.error(f"Error loading credentials: {e}")
                self.credentials = None

        # Refresh if expired
        if self.credentials and self.credentials.expired and self.credentials.refresh_token:
            try:
                self.credentials.refresh(Request())
                self._save_credentials()
                logger.info("Credentials refreshed successfully")
            except Exception as e:
                logger.error(f"Error refreshing credentials: {e}")
                self.credentials = None
                raise AuthenticationError(f"Failed to refresh credentials: {e}")

        return self.credentials if self.credentials and self.credentials.valid else None

    def is_authenticated(self) -> bool:
        """Check if valid credentials exist.

        Returns:
            True if authenticated, False otherwise
        """
        try:
            creds = self.get_credentials()
            return creds is not None and creds.valid
        except Exception:
            return False

    def get_auth_url(self) -> str:
        """Generate OAuth2 authorization URL.

        Returns:
            Authorization URL for user to visit

        Raises:
            AuthenticationError: If OAuth2 credentials file not found
        """
        # Find OAuth2 credentials file
        cred_files = glob(OAUTH2_CREDENTIALS_PATH)
        if not cred_files:
            raise AuthenticationError(
                f"OAuth2 credentials file not found at: {OAUTH2_CREDENTIALS_PATH}. "
                "Please download it from Google Cloud Console and place in Pri/ folder."
            )

        cred_file = cred_files[0]
        logger.info(f"Using credentials file: {cred_file}")

        try:
            # Create flow with explicit scopes
            self.flow = Flow.from_client_secrets_file(
                cred_file,
                scopes=SCOPES,
                redirect_uri=OAUTH_REDIRECT_URI
            )

            # Generate authorization URL with all required parameters
            auth_url, state = self.flow.authorization_url(
                access_type='offline',
                include_granted_scopes='true',
                prompt='consent',
                state=None  # Generate new state
            )

            logger.info("Generated authorization URL")
            logger.info(f"Scopes: {SCOPES}")
            return auth_url

        except Exception as e:
            logger.error(f"Error generating auth URL: {e}")
            raise AuthenticationError(f"Failed to generate auth URL: {e}")

    def handle_callback(self, code: str) -> None:
        """Handle OAuth2 callback and exchange code for credentials.

        Args:
            code: Authorization code from Google

        Raises:
            AuthenticationError: If token exchange fails
        """
        if not self.flow:
            raise AuthenticationError("OAuth flow not initiated. Call get_auth_url() first.")

        try:
            # Exchange authorization code for credentials
            self.flow.fetch_token(code=code)
            self.credentials = self.flow.credentials

            # Save credentials
            self._save_credentials()
            logger.info("Successfully obtained and saved credentials")

        except Exception as e:
            logger.error(f"Error handling callback: {e}")
            raise AuthenticationError(f"Failed to exchange code for token: {e}")

    def _save_credentials(self) -> None:
        """Save credentials to token file.

        Raises:
            AuthenticationError: If credentials cannot be saved
        """
        if not self.credentials:
            raise AuthenticationError("No credentials to save")

        try:
            token_path = Path(TOKEN_STORAGE_PATH)
            token_path.parent.mkdir(parents=True, exist_ok=True)

            # Save credentials
            with open(token_path, 'w') as token_file:
                token_file.write(self.credentials.to_json())

            # Set restrictive permissions (user read/write only)
            if os.name != 'nt':  # Unix-like systems
                os.chmod(token_path, 0o600)

            logger.info(f"Credentials saved to: {token_path}")

        except Exception as e:
            logger.error(f"Error saving credentials: {e}")
            raise AuthenticationError(f"Failed to save credentials: {e}")

    def get_user_email(self) -> Optional[str]:
        """Get authenticated user's email address.

        Returns:
            Email address or None if not available
        """
        if not self.credentials:
            return None

        try:
            # Parse token info
            token_path = Path(TOKEN_STORAGE_PATH)
            if token_path.exists():
                with open(token_path, 'r') as f:
                    token_data = json.load(f)
                    # Email might be in the token data
                    return token_data.get('email')
        except Exception as e:
            logger.error(f"Error getting user email: {e}")

        return None

    def revoke_credentials(self) -> None:
        """Revoke and delete stored credentials."""
        try:
            if self.credentials:
                # Revoke the credentials
                self.credentials.revoke(Request())
                logger.info("Credentials revoked")

            # Delete token file
            token_path = Path(TOKEN_STORAGE_PATH)
            if token_path.exists():
                token_path.unlink()
                logger.info("Token file deleted")

            self.credentials = None

        except Exception as e:
            logger.error(f"Error revoking credentials: {e}")


# Global OAuth handler instance
_oauth_handler = OAuth2Handler()


def get_oauth_handler() -> OAuth2Handler:
    """Get the global OAuth2 handler instance.

    Returns:
        OAuth2Handler instance
    """
    return _oauth_handler
