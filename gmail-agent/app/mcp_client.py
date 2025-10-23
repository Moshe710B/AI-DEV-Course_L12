"""MCP Server client for Gmail API communication."""

import time
import requests
from typing import Dict, List, Optional, Any
from datetime import datetime

from app.config import (
    MCP_SERVER_URL,
    MCP_TIMEOUT,
    MCP_MAX_RETRIES,
    MCP_RETRY_DELAY
)


class MCPClientError(Exception):
    """Base exception for MCP client errors."""
    pass


class MCPServerUnavailableError(MCPClientError):
    """Raised when MCP server is not reachable."""
    pass


class MCPAuthenticationError(MCPClientError):
    """Raised when authentication fails."""
    pass


class MCPClient:
    """Client for communicating with the local MCP server."""

    def __init__(self, server_url: str = MCP_SERVER_URL, timeout: int = MCP_TIMEOUT):
        """Initialize MCP client.

        Args:
            server_url: Base URL of the MCP server
            timeout: Request timeout in seconds
        """
        self.server_url = server_url.rstrip('/')
        self.timeout = timeout

    def check_health(self) -> bool:
        """Check if MCP server is running and responsive.

        Returns:
            True if server is healthy, False otherwise
        """
        try:
            response = requests.get(
                f"{self.server_url}/health",
                timeout=5
            )
            return response.status_code == 200
        except requests.exceptions.RequestException:
            return False

    def check_auth_status(self) -> Dict[str, Any]:
        """Check authentication status with Gmail API.

        Returns:
            Dictionary with auth status information

        Raises:
            MCPServerUnavailableError: If server is unreachable
        """
        try:
            response = requests.get(
                f"{self.server_url}/auth/status",
                timeout=self.timeout
            )
            response.raise_for_status()
            return response.json()
        except requests.exceptions.ConnectionError:
            raise MCPServerUnavailableError(
                "Cannot connect to MCP server. Please ensure it's running on "
                f"{self.server_url}"
            )
        except requests.exceptions.Timeout:
            raise MCPServerUnavailableError(
                "MCP server is not responding. Request timed out."
            )
        except requests.exceptions.RequestException as e:
            raise MCPClientError(f"Error checking auth status: {str(e)}")

    def fetch_emails(
        self,
        sender: Optional[str] = None,
        keywords: Optional[str] = None,
        date_range: Optional[Dict[str, str]] = None,
        max_results: int = 50
    ) -> Dict[str, Any]:
        """Fetch emails from Gmail via MCP server.

        Args:
            sender: Filter by sender email address
            keywords: Search keywords in subject/body
            date_range: Dictionary with 'start' and 'end' date strings (YYYY-MM-DD)
            max_results: Maximum number of results to return

        Returns:
            Dictionary containing 'emails', 'total_count', and 'returned_count'

        Raises:
            MCPServerUnavailableError: If server is unreachable
            MCPAuthenticationError: If authentication fails
            MCPClientError: For other errors
        """
        # Build request payload
        payload = {}
        if sender:
            payload['sender'] = sender
        if keywords:
            payload['keywords'] = keywords
        if date_range:
            payload['date_range'] = date_range
        if max_results:
            payload['max_results'] = max_results

        # Retry logic with exponential backoff
        last_exception = None
        for attempt in range(MCP_MAX_RETRIES + 1):
            try:
                response = requests.post(
                    f"{self.server_url}/fetch-emails",
                    json=payload,
                    timeout=self.timeout,
                    headers={"Content-Type": "application/json"}
                )

                # Handle different status codes
                if response.status_code == 200:
                    return response.json()
                elif response.status_code == 401:
                    error_data = response.json() if response.content else {}
                    raise MCPAuthenticationError(
                        error_data.get('error', 'Gmail authentication required. '
                                      'Please authenticate at /auth/start')
                    )
                elif response.status_code == 400:
                    error_data = response.json() if response.content else {}
                    raise MCPClientError(
                        f"Invalid request: {error_data.get('error', 'Bad request')}"
                    )
                else:
                    response.raise_for_status()

            except requests.exceptions.ConnectionError as e:
                last_exception = MCPServerUnavailableError(
                    "Cannot connect to MCP server. Please ensure it's running on "
                    f"{self.server_url}"
                )
            except requests.exceptions.Timeout as e:
                last_exception = MCPServerUnavailableError(
                    "MCP server is not responding. Request timed out."
                )
            except (MCPAuthenticationError, MCPClientError):
                # Don't retry on auth or client errors
                raise
            except requests.exceptions.RequestException as e:
                last_exception = MCPClientError(f"Error fetching emails: {str(e)}")

            # If this wasn't the last attempt, wait before retrying
            if attempt < MCP_MAX_RETRIES:
                time.sleep(MCP_RETRY_DELAY * (2 ** attempt))  # Exponential backoff
            else:
                # Last attempt failed, raise the exception
                if last_exception:
                    raise last_exception

        # This should never be reached, but just in case
        raise MCPClientError("Failed to fetch emails after multiple retries")


# Convenience function for creating client instance
def get_mcp_client() -> MCPClient:
    """Get an instance of the MCP client with default configuration."""
    return MCPClient()
