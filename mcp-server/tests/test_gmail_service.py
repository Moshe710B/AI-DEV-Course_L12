"""Unit tests for Gmail service."""

import pytest
from unittest.mock import Mock, patch
from app.gmail_service import GmailService, GmailServiceError


class TestGmailService:
    """Test cases for GmailService."""

    def setup_method(self):
        """Set up test fixtures."""
        self.service = GmailService()

    def test_build_query_sender_only(self):
        """Test building query with sender only."""
        query = self.service.build_query(sender="john@example.com")
        assert query == "from:john@example.com"

    def test_build_query_keywords_only(self):
        """Test building query with keywords only."""
        query = self.service.build_query(keywords="meeting")
        assert query == "subject:meeting"

    def test_build_query_date_range_only(self):
        """Test building query with date range only."""
        date_range = {"start": "2024-01-01", "end": "2024-01-31"}
        query = self.service.build_query(date_range=date_range)
        assert "after:2024/01/01" in query
        assert "before:2024/01/31" in query

    def test_build_query_combined(self):
        """Test building query with multiple filters."""
        date_range = {"start": "2024-01-01", "end": "2024-01-31"}
        query = self.service.build_query(
            sender="john@example.com",
            keywords="report",
            date_range=date_range
        )
        assert "from:john@example.com" in query
        assert "subject:report" in query
        assert "after:2024/01/01" in query
        assert "before:2024/01/31" in query

    def test_parse_from_header_with_name(self):
        """Test parsing From header with name and email."""
        from_header = "John Doe <john@example.com>"
        name, email = self.service._parse_from_header(from_header)
        assert name == "John Doe"
        assert email == "john@example.com"

    def test_parse_from_header_email_only(self):
        """Test parsing From header with email only."""
        from_header = "john@example.com"
        name, email = self.service._parse_from_header(from_header)
        assert name == "john@example.com"
        assert email == "john@example.com"

    def test_parse_date(self):
        """Test parsing email date."""
        date_str = "Mon, 15 Jan 2024 09:30:00 +0000"
        iso_date = self.service._parse_date(date_str)
        assert "2024-01-15" in iso_date
        assert "T" in iso_date  # ISO format

    @patch('app.gmail_service.get_oauth_handler')
    @patch('app.gmail_service.build')
    def test_get_service_authenticated(self, mock_build, mock_get_oauth):
        """Test getting Gmail service when authenticated."""
        mock_creds = Mock()
        mock_oauth = Mock()
        mock_oauth.get_credentials.return_value = mock_creds
        mock_get_oauth.return_value = mock_oauth

        mock_gmail_service = Mock()
        mock_build.return_value = mock_gmail_service

        service = self.service._get_service()

        assert service == mock_gmail_service
        mock_build.assert_called_once_with('gmail', 'v1', credentials=mock_creds)

    @patch('app.gmail_service.get_oauth_handler')
    def test_get_service_not_authenticated(self, mock_get_oauth):
        """Test getting Gmail service when not authenticated."""
        mock_oauth = Mock()
        mock_oauth.get_credentials.return_value = None
        mock_get_oauth.return_value = mock_oauth

        with pytest.raises(GmailServiceError):
            self.service._get_service()


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
