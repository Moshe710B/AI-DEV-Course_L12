"""Gmail API service wrapper."""

import logging
from typing import List, Dict, Any, Optional
from datetime import datetime
from email.utils import parsedate_to_datetime

from googleapiclient.discovery import build
from googleapiclient.errors import HttpError

from app.auth import get_oauth_handler
from app.config import GMAIL_MAX_RESULTS

logger = logging.getLogger(__name__)


class GmailServiceError(Exception):
    """Base exception for Gmail service errors."""
    pass


class GmailService:
    """Wrapper for Gmail API operations."""

    def __init__(self):
        """Initialize Gmail service."""
        self.service = None

    def _get_service(self):
        """Get or create Gmail API service instance.

        Returns:
            Gmail API service instance

        Raises:
            GmailServiceError: If service cannot be created
        """
        if self.service:
            return self.service

        oauth_handler = get_oauth_handler()
        credentials = oauth_handler.get_credentials()

        if not credentials:
            raise GmailServiceError("Not authenticated. Please authenticate first.")

        try:
            self.service = build('gmail', 'v1', credentials=credentials)
            return self.service
        except Exception as e:
            logger.error(f"Error creating Gmail service: {e}")
            raise GmailServiceError(f"Failed to create Gmail service: {e}")

    def get_user_email(self) -> str:
        """Get the authenticated user's email address.

        Returns:
            User's email address

        Raises:
            GmailServiceError: If email cannot be retrieved
        """
        try:
            service = self._get_service()
            profile = service.users().getProfile(userId='me').execute()
            return profile.get('emailAddress', 'unknown')
        except HttpError as e:
            logger.error(f"Error getting user profile: {e}")
            raise GmailServiceError(f"Failed to get user email: {e}")

    def build_query(
        self,
        sender: Optional[str] = None,
        keywords: Optional[str] = None,
        date_range: Optional[Dict[str, str]] = None
    ) -> str:
        """Build Gmail search query from parameters.

        Args:
            sender: Filter by sender email address
            keywords: Search keywords
            date_range: Dict with 'start' and 'end' dates (YYYY-MM-DD)

        Returns:
            Gmail search query string
        """
        query_parts = []

        if sender:
            query_parts.append(f"from:{sender}")

        if keywords:
            # Search in subject by default, but will also search body
            query_parts.append(f"subject:{keywords}")

        if date_range:
            if 'start' in date_range and date_range['start']:
                # Convert YYYY-MM-DD to YYYY/MM/DD for Gmail
                start_date = date_range['start'].replace('-', '/')
                query_parts.append(f"after:{start_date}")

            if 'end' in date_range and date_range['end']:
                end_date = date_range['end'].replace('-', '/')
                query_parts.append(f"before:{end_date}")

        # Combine all parts with spaces (implicit AND)
        query = " ".join(query_parts)
        logger.info(f"Built Gmail query: {query}")
        return query

    def fetch_emails(
        self,
        sender: Optional[str] = None,
        keywords: Optional[str] = None,
        date_range: Optional[Dict[str, str]] = None,
        max_results: int = 50
    ) -> Dict[str, Any]:
        """Fetch emails matching the criteria.

        Args:
            sender: Filter by sender email
            keywords: Search keywords
            date_range: Date range filter
            max_results: Maximum number of results

        Returns:
            Dictionary with 'emails', 'total_count', 'returned_count'

        Raises:
            GmailServiceError: If fetch fails
        """
        try:
            service = self._get_service()

            # Build query
            query = self.build_query(sender, keywords, date_range)

            # Limit max results
            max_results = min(max_results, GMAIL_MAX_RESULTS)

            # List messages
            logger.info(f"Fetching emails with query: {query}")
            result = service.users().messages().list(
                userId='me',
                q=query if query else None,
                maxResults=max_results
            ).execute()

            messages = result.get('messages', [])
            total_count = result.get('resultSizeEstimate', 0)

            logger.info(f"Found {total_count} emails, fetching details for {len(messages)}")

            # Fetch full message details
            emails = []
            for msg in messages:
                try:
                    email_data = self._get_message_details(service, msg['id'])
                    if email_data:
                        emails.append(email_data)
                except Exception as e:
                    logger.warning(f"Error fetching message {msg['id']}: {e}")
                    continue

            return {
                'emails': emails,
                'total_count': total_count,
                'returned_count': len(emails)
            }

        except HttpError as e:
            logger.error(f"Gmail API error: {e}")
            raise GmailServiceError(f"Gmail API error: {e}")
        except Exception as e:
            logger.error(f"Error fetching emails: {e}")
            raise GmailServiceError(f"Failed to fetch emails: {e}")

    def _get_message_details(self, service, message_id: str) -> Optional[Dict[str, Any]]:
        """Get detailed information for a message.

        Args:
            service: Gmail service instance
            message_id: Message ID

        Returns:
            Dictionary with email details or None if failed
        """
        try:
            message = service.users().messages().get(
                userId='me',
                id=message_id,
                format='full'
            ).execute()

            # Extract headers
            headers = message['payload'].get('headers', [])
            headers_dict = {h['name'].lower(): h['value'] for h in headers}

            # Extract fields
            from_header = headers_dict.get('from', '')
            subject = headers_dict.get('subject', '(No subject)')
            date_str = headers_dict.get('date', '')
            snippet = message.get('snippet', '')

            # Parse sender name and email
            from_name, from_email = self._parse_from_header(from_header)

            # Parse date
            date_iso = self._parse_date(date_str)

            return {
                'id': message_id,
                'date': date_iso,
                'from': from_email,
                'from_name': from_name,
                'subject': subject,
                'snippet': snippet[:150]  # Truncate to 150 chars
            }

        except Exception as e:
            logger.error(f"Error getting message details for {message_id}: {e}")
            return None

    def _parse_from_header(self, from_header: str) -> tuple:
        """Parse From header into name and email.

        Args:
            from_header: From header value

        Returns:
            Tuple of (name, email)
        """
        try:
            # Format: "Name <email@example.com>" or just "email@example.com"
            if '<' in from_header and '>' in from_header:
                name = from_header.split('<')[0].strip().strip('"')
                email = from_header.split('<')[1].split('>')[0].strip()
                return (name, email)
            else:
                # Just email
                return (from_header.strip(), from_header.strip())
        except Exception:
            return (from_header, from_header)

    def _parse_date(self, date_str: str) -> str:
        """Parse email date to ISO 8601 format.

        Args:
            date_str: Date string from email header

        Returns:
            ISO 8601 formatted date string
        """
        try:
            # Parse email date format
            dt = parsedate_to_datetime(date_str)
            # Convert to ISO 8601
            return dt.isoformat()
        except Exception as e:
            logger.warning(f"Error parsing date '{date_str}': {e}")
            # Return current time as fallback
            return datetime.now().isoformat()


# Global Gmail service instance
_gmail_service = GmailService()


def get_gmail_service() -> GmailService:
    """Get the global Gmail service instance.

    Returns:
        GmailService instance
    """
    return _gmail_service
