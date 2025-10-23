"""Natural language query parser for Gmail queries."""

import re
from datetime import datetime, timedelta
from typing import Dict, Optional, Tuple
from dateutil import parser as date_parser
from dateutil.relativedelta import relativedelta

from app.config import DEFAULT_DATE_RANGE_DAYS


class QueryParseError(Exception):
    """Raised when query cannot be parsed."""
    pass


class QueryParser:
    """Parse natural language queries into structured parameters."""

    # Email regex pattern
    EMAIL_PATTERN = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'

    # Relative date patterns
    RELATIVE_DATE_PATTERNS = {
        r'\b(yesterday|yday)\b': lambda: datetime.now() - timedelta(days=1),
        r'\b(today|now)\b': lambda: datetime.now(),
        r'\b(last|past)\s+(\d+)\s+(day|days)\b': lambda m: datetime.now() - timedelta(days=int(m.group(2))),
        r'\b(last|past)\s+(week)\b': lambda: datetime.now() - timedelta(weeks=1),
        r'\b(last|past)\s+(\d+)\s+(week|weeks)\b': lambda m: datetime.now() - timedelta(weeks=int(m.group(2))),
        r'\b(last|past)\s+(month)\b': lambda: datetime.now() - relativedelta(months=1),
        r'\b(last|past)\s+(\d+)\s+(month|months)\b': lambda m: datetime.now() - relativedelta(months=int(m.group(2))),
    }

    # Keywords that indicate sender filter
    SENDER_KEYWORDS = ['from', 'sender', 'sent by', 'by']

    # Keywords that indicate content search
    CONTENT_KEYWORDS = ['about', 'containing', 'with', 'regarding', 'subject']

    def __init__(self):
        """Initialize the query parser."""
        pass

    def parse(self, query: str) -> Dict[str, any]:
        """Parse a natural language query into structured parameters.

        Args:
            query: Natural language query string

        Returns:
            Dictionary with keys: sender, keywords, date_range, max_results

        Raises:
            QueryParseError: If query is invalid or cannot be parsed
        """
        if not query or not query.strip():
            raise QueryParseError("Query cannot be empty")

        query = query.strip()
        params = {}

        # Extract sender
        sender = self._extract_sender(query)
        if sender:
            params['sender'] = sender

        # Extract keywords
        keywords = self._extract_keywords(query)
        if keywords:
            params['keywords'] = keywords

        # Extract date range
        date_range = self._extract_date_range(query)
        if date_range:
            params['date_range'] = date_range

        # If no date range specified, use default
        if 'date_range' not in params:
            # Default to last N days
            end_date = datetime.now()
            start_date = end_date - timedelta(days=DEFAULT_DATE_RANGE_DAYS)
            params['date_range'] = {
                'start': start_date.strftime('%Y-%m-%d'),
                'end': end_date.strftime('%Y-%m-%d')
            }

        return params

    def _extract_sender(self, query: str) -> Optional[str]:
        """Extract sender email from query.

        Args:
            query: Query string

        Returns:
            Email address if found, None otherwise
        """
        # First, try to find email addresses
        emails = re.findall(self.EMAIL_PATTERN, query)
        if emails:
            return emails[0]  # Return first email found

        # Look for sender patterns like "from john" or "emails from sarah"
        for keyword in self.SENDER_KEYWORDS:
            pattern = rf'\b{keyword}\s+([A-Za-z0-9._%+-@]+(?:\s+[A-Za-z0-9._%+-@]+)?)\b'
            match = re.search(pattern, query, re.IGNORECASE)
            if match:
                sender = match.group(1).strip()
                # Check if it's already an email
                if '@' in sender:
                    return sender
                # Otherwise, return as-is (could be a name)
                return sender

        return None

    def _extract_keywords(self, query: str) -> Optional[str]:
        """Extract search keywords from query.

        Args:
            query: Query string

        Returns:
            Keywords string if found, None otherwise
        """
        # Remove sender part to avoid including it in keywords
        query_copy = query

        # Remove email addresses
        query_copy = re.sub(self.EMAIL_PATTERN, '', query_copy)

        # Remove sender phrases
        for keyword in self.SENDER_KEYWORDS:
            query_copy = re.sub(rf'\b{keyword}\s+\w+', '', query_copy, flags=re.IGNORECASE)

        # Look for content keywords
        for keyword in self.CONTENT_KEYWORDS:
            # Pattern like "about invoice" or "containing 'project update'"
            patterns = [
                rf'\b{keyword}\s+"([^"]+)"',  # "about 'something'"
                rf'\b{keyword}\s+\'([^\']+)\'',  # "about 'something'"
                rf'\b{keyword}\s+([A-Za-z0-9\s]+?)(?:\s+from|\s+sent|\s+last|\s+past|$)',  # "about invoice"
            ]

            for pattern in patterns:
                match = re.search(pattern, query_copy, re.IGNORECASE)
                if match:
                    return match.group(1).strip()

        return None

    def _extract_date_range(self, query: str) -> Optional[Dict[str, str]]:
        """Extract date range from query.

        Args:
            query: Query string

        Returns:
            Dictionary with 'start' and 'end' dates in YYYY-MM-DD format, or None
        """
        # Check for relative dates
        for pattern, date_func in self.RELATIVE_DATE_PATTERNS.items():
            match = re.search(pattern, query, re.IGNORECASE)
            if match:
                start_date = date_func(match) if callable(date_func(match)) else date_func()
                end_date = datetime.now()

                return {
                    'start': start_date.strftime('%Y-%m-%d'),
                    'end': end_date.strftime('%Y-%m-%d')
                }

        # Check for "between X and Y" pattern
        between_match = re.search(
            r'\bbetween\s+([^\s]+(?:\s+\d+)?(?:,?\s+\d{4})?)\s+and\s+([^\s]+(?:\s+\d+)?(?:,?\s+\d{4})?)\b',
            query,
            re.IGNORECASE
        )
        if between_match:
            try:
                start_str = between_match.group(1)
                end_str = between_match.group(2)

                start_date = date_parser.parse(start_str, fuzzy=True)
                end_date = date_parser.parse(end_str, fuzzy=True)

                return {
                    'start': start_date.strftime('%Y-%m-%d'),
                    'end': end_date.strftime('%Y-%m-%d')
                }
            except (ValueError, AttributeError):
                pass  # Fall through to try other patterns

        # Check for absolute dates (YYYY-MM-DD, Jan 15, etc.)
        # Look for "from DATE" or "since DATE" or "after DATE"
        date_patterns = [
            r'\b(?:from|since|after)\s+(\d{4}-\d{2}-\d{2})\b',
            r'\b(?:from|since|after)\s+([A-Za-z]+\s+\d{1,2}(?:,?\s+\d{4})?)\b',
        ]

        for pattern in date_patterns:
            match = re.search(pattern, query, re.IGNORECASE)
            if match:
                try:
                    start_date = date_parser.parse(match.group(1), fuzzy=True)
                    end_date = datetime.now()

                    return {
                        'start': start_date.strftime('%Y-%m-%d'),
                        'end': end_date.strftime('%Y-%m-%d')
                    }
                except (ValueError, AttributeError):
                    pass

        return None


# Convenience function
def parse_query(query: str) -> Dict[str, any]:
    """Parse a natural language query.

    Args:
        query: Natural language query string

    Returns:
        Dictionary with parsed parameters
    """
    parser = QueryParser()
    return parser.parse(query)
