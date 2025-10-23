"""API route handlers for MCP Server."""

import logging
import secrets
from typing import Optional
from datetime import datetime

from fastapi import APIRouter, HTTPException, Query, Request
from fastapi.responses import RedirectResponse, JSONResponse

from app.models import (
    FetchEmailsRequest,
    FetchEmailsResponse,
    EmailData,
    ErrorResponse,
    HealthResponse,
    AuthStatusResponse,
    AuthStartResponse
)
from app.auth import get_oauth_handler, AuthenticationError
from app.gmail_service import get_gmail_service, GmailServiceError
from app.config import SCOPES

logger = logging.getLogger(__name__)

# Create router
router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint.

    Returns:
        Health status information
    """
    from app import __version__
    return HealthResponse(
        status="ok",
        version=__version__,
        timestamp=datetime.now().isoformat()
    )


@router.get("/auth/status", response_model=AuthStatusResponse)
async def auth_status():
    """Check authentication status.

    Returns:
        Authentication status information
    """
    oauth_handler = get_oauth_handler()

    try:
        is_authenticated = oauth_handler.is_authenticated()

        if is_authenticated:
            # Get user email
            gmail_service = get_gmail_service()
            try:
                email = gmail_service.get_user_email()
            except Exception:
                email = oauth_handler.get_user_email()

            # Get token expiration (if available)
            creds = oauth_handler.get_credentials()
            expires_at = None
            if creds and hasattr(creds, 'expiry') and creds.expiry:
                expires_at = creds.expiry.isoformat()

            return AuthStatusResponse(
                authenticated=True,
                email=email,
                scopes=SCOPES,
                token_expires_at=expires_at
            )
        else:
            return AuthStatusResponse(
                authenticated=False,
                email=None,
                scopes=[],
                token_expires_at=None
            )

    except Exception as e:
        logger.error(f"Error checking auth status: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Error checking authentication status: {str(e)}"
        )


@router.get("/auth/start", response_model=AuthStartResponse)
async def auth_start():
    """Initiate OAuth2 authentication flow.

    Returns:
        Authorization URL for user to visit
    """
    oauth_handler = get_oauth_handler()

    try:
        auth_url = oauth_handler.get_auth_url()
        return AuthStartResponse(
            auth_url=auth_url,
            message="Please visit the auth_url to grant Gmail access"
        )
    except AuthenticationError as e:
        logger.error(f"Authentication error: {e}")
        raise HTTPException(
            status_code=500,
            detail=str(e)
        )


@router.get("/auth/callback")
async def auth_callback(
    code: Optional[str] = Query(None, description="Authorization code from Google"),
    error: Optional[str] = Query(None, description="Error from OAuth provider")
):
    """Handle OAuth2 callback from Google.

    Args:
        code: Authorization code
        error: Error message if authorization failed

    Returns:
        Success or error message
    """
    if error:
        logger.error(f"OAuth callback error: {error}")
        return JSONResponse(
            status_code=400,
            content={
                "error": f"Authorization failed: {error}",
                "message": "Please try the authentication process again."
            }
        )

    if not code:
        return JSONResponse(
            status_code=400,
            content={
                "error": "Missing authorization code",
                "message": "No authorization code received from Google."
            }
        )

    oauth_handler = get_oauth_handler()

    try:
        oauth_handler.handle_callback(code)
        logger.info("OAuth callback handled successfully")

        return JSONResponse(
            content={
                "status": "success",
                "message": "Authentication successful! You can now close this window and use the MCP server.",
                "authenticated": True
            }
        )

    except AuthenticationError as e:
        logger.error(f"Error handling callback: {e}")
        return JSONResponse(
            status_code=500,
            content={
                "error": str(e),
                "message": "Failed to complete authentication. Please try again."
            }
        )


@router.post("/fetch-emails", response_model=FetchEmailsResponse)
async def fetch_emails(request: FetchEmailsRequest):
    """Fetch emails from Gmail based on filter criteria.

    Args:
        request: Email fetch request with filters

    Returns:
        List of matching emails

    Raises:
        HTTPException: On authentication or API errors
    """
    logger.info(f"Fetch emails request: sender={request.sender}, "
                f"keywords={request.keywords}, max_results={request.max_results}")

    # Check authentication
    oauth_handler = get_oauth_handler()
    if not oauth_handler.is_authenticated():
        raise HTTPException(
            status_code=401,
            detail="Gmail authentication required. Please authenticate at /auth/start"
        )

    # Fetch emails
    gmail_service = get_gmail_service()

    try:
        # Convert date_range to dict if provided
        date_range_dict = None
        if request.date_range:
            date_range_dict = {
                'start': request.date_range.start,
                'end': request.date_range.end
            }

        result = gmail_service.fetch_emails(
            sender=request.sender,
            keywords=request.keywords,
            date_range=date_range_dict,
            max_results=request.max_results or 50
        )

        # Convert to response model
        emails = [
            EmailData(
                id=email['id'],
                date=email['date'],
                from_=email['from'],
                from_name=email['from_name'],
                subject=email['subject'],
                snippet=email['snippet']
            )
            for email in result['emails']
        ]

        return FetchEmailsResponse(
            emails=emails,
            total_count=result['total_count'],
            returned_count=result['returned_count']
        )

    except GmailServiceError as e:
        logger.error(f"Gmail service error: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Failed to fetch emails from Gmail API: {str(e)}"
        )
    except Exception as e:
        logger.error(f"Unexpected error fetching emails: {e}")
        raise HTTPException(
            status_code=500,
            detail=f"Unexpected error: {str(e)}"
        )
