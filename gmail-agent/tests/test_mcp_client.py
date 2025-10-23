"""Unit tests for MCP client."""

import pytest
from unittest.mock import Mock, patch
from app.mcp_client import (
    MCPClient,
    MCPClientError,
    MCPServerUnavailableError,
    MCPAuthenticationError
)


class TestMCPClient:
    """Test cases for MCPClient."""

    def setup_method(self):
        """Set up test fixtures."""
        self.client = MCPClient(server_url="http://localhost:8000", timeout=10)

    @patch('app.mcp_client.requests.get')
    def test_check_health_success(self, mock_get):
        """Test successful health check."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_get.return_value = mock_response

        assert self.client.check_health() is True
        mock_get.assert_called_once_with(
            "http://localhost:8000/health",
            timeout=5
        )

    @patch('app.mcp_client.requests.get')
    def test_check_health_failure(self, mock_get):
        """Test failed health check."""
        mock_get.side_effect = Exception("Connection error")

        assert self.client.check_health() is False

    @patch('app.mcp_client.requests.get')
    def test_check_auth_status_authenticated(self, mock_get):
        """Test checking auth status when authenticated."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'authenticated': True,
            'email': 'test@example.com'
        }
        mock_get.return_value = mock_response

        status = self.client.check_auth_status()

        assert status['authenticated'] is True
        assert status['email'] == 'test@example.com'

    @patch('app.mcp_client.requests.post')
    def test_fetch_emails_success(self, mock_post):
        """Test successful email fetch."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'emails': [
                {
                    'id': 'msg1',
                    'from': 'test@example.com',
                    'subject': 'Test',
                    'snippet': 'Test email'
                }
            ],
            'total_count': 1,
            'returned_count': 1
        }
        mock_post.return_value = mock_response

        result = self.client.fetch_emails(
            sender='test@example.com',
            keywords='test'
        )

        assert len(result['emails']) == 1
        assert result['total_count'] == 1
        mock_post.assert_called_once()

    @patch('app.mcp_client.requests.post')
    def test_fetch_emails_authentication_error(self, mock_post):
        """Test handling authentication error."""
        mock_response = Mock()
        mock_response.status_code = 401
        mock_response.json.return_value = {
            'error': 'Authentication required'
        }
        mock_response.content = b'{"error": "Authentication required"}'
        mock_post.return_value = mock_response

        with pytest.raises(MCPAuthenticationError):
            self.client.fetch_emails()

    @patch('app.mcp_client.requests.post')
    def test_fetch_emails_bad_request(self, mock_post):
        """Test handling bad request error."""
        mock_response = Mock()
        mock_response.status_code = 400
        mock_response.json.return_value = {
            'error': 'Invalid date format'
        }
        mock_response.content = b'{"error": "Invalid date format"}'
        mock_post.return_value = mock_response

        with pytest.raises(MCPClientError):
            self.client.fetch_emails()

    @patch('app.mcp_client.requests.post')
    def test_fetch_emails_retry_on_connection_error(self, mock_post):
        """Test retry logic on connection errors."""
        from requests.exceptions import ConnectionError

        # First two calls fail, third succeeds
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = {
            'emails': [],
            'total_count': 0,
            'returned_count': 0
        }

        mock_post.side_effect = [
            ConnectionError("Connection failed"),
            ConnectionError("Connection failed"),
            mock_response
        ]

        result = self.client.fetch_emails()

        assert result['total_count'] == 0
        assert mock_post.call_count == 3


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
