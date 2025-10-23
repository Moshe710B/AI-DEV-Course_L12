"""Unit tests for query parser."""

import pytest
from datetime import datetime, timedelta
from app.query_parser import QueryParser, QueryParseError


class TestQueryParser:
    """Test cases for QueryParser."""

    def setup_method(self):
        """Set up test fixtures."""
        self.parser = QueryParser()

    def test_extract_sender_email(self):
        """Test extracting sender email from query."""
        query = "Show me emails from john@example.com"
        params = self.parser.parse(query)
        assert params['sender'] == 'john@example.com'

    def test_extract_sender_name(self):
        """Test extracting sender name from query."""
        query = "Get emails from Sarah"
        params = self.parser.parse(query)
        assert params['sender'] == 'Sarah'

    def test_extract_keywords(self):
        """Test extracting keywords from query."""
        query = "Show me emails about meeting"
        params = self.parser.parse(query)
        assert params['keywords'] == 'meeting'

    def test_extract_keywords_quoted(self):
        """Test extracting quoted keywords."""
        query = "Find emails containing 'project update'"
        params = self.parser.parse(query)
        assert params['keywords'] == 'project update'

    def test_relative_date_yesterday(self):
        """Test parsing 'yesterday' date."""
        query = "Show me emails from yesterday"
        params = self.parser.parse(query)

        assert 'date_range' in params
        # Verify it's approximately yesterday
        expected = (datetime.now() - timedelta(days=1)).strftime('%Y-%m-%d')
        assert params['date_range']['start'] == expected

    def test_relative_date_last_week(self):
        """Test parsing 'last week' date."""
        query = "Show me emails from last week"
        params = self.parser.parse(query)

        assert 'date_range' in params
        # Verify it's approximately one week ago
        expected = (datetime.now() - timedelta(weeks=1)).strftime('%Y-%m-%d')
        assert params['date_range']['start'] == expected

    def test_relative_date_past_30_days(self):
        """Test parsing 'past 30 days'."""
        query = "Find emails from the past 30 days"
        params = self.parser.parse(query)

        assert 'date_range' in params
        expected = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        assert params['date_range']['start'] == expected

    def test_combined_query(self):
        """Test parsing combined query with sender, keywords, and date."""
        query = "Show me emails from john@example.com about meeting from last week"
        params = self.parser.parse(query)

        assert params['sender'] == 'john@example.com'
        assert params['keywords'] == 'meeting'
        assert 'date_range' in params

    def test_empty_query(self):
        """Test that empty query raises error."""
        with pytest.raises(QueryParseError):
            self.parser.parse("")

    def test_default_date_range(self):
        """Test that default date range is applied when no date specified."""
        query = "Show me emails from john@example.com"
        params = self.parser.parse(query)

        assert 'date_range' in params
        # Should have a default date range
        assert 'start' in params['date_range']
        assert 'end' in params['date_range']


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
