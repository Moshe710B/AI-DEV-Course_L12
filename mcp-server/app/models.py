"""Pydantic models for request and response validation."""

from typing import Optional, List
from datetime import datetime
from pydantic import BaseModel, Field, field_validator


class DateRange(BaseModel):
    """Date range for filtering emails."""
    start: str = Field(..., description="Start date in YYYY-MM-DD format")
    end: str = Field(..., description="End date in YYYY-MM-DD format")

    @field_validator('start', 'end')
    @classmethod
    def validate_date_format(cls, v):
        """Validate date format is YYYY-MM-DD."""
        try:
            datetime.strptime(v, '%Y-%m-%d')
            return v
        except ValueError:
            raise ValueError("Date must be in YYYY-MM-DD format")


class FetchEmailsRequest(BaseModel):
    """Request model for fetching emails."""
    sender: Optional[str] = Field(None, description="Filter by sender email address")
    keywords: Optional[str] = Field(None, description="Search keywords in subject/body")
    date_range: Optional[DateRange] = Field(None, description="Filter by date range")
    max_results: Optional[int] = Field(50, ge=1, le=100, description="Maximum results (1-100)")


class EmailData(BaseModel):
    """Individual email data."""
    id: str = Field(..., description="Gmail message ID")
    date: str = Field(..., description="ISO 8601 timestamp")
    from_: str = Field(..., alias="from", description="Sender email address")
    from_name: str = Field(..., description="Sender display name")
    subject: str = Field(..., description="Email subject")
    snippet: str = Field(..., description="Email preview snippet")

    model_config = {
        "populate_by_name": True
    }


class FetchEmailsResponse(BaseModel):
    """Response model for fetching emails."""
    emails: List[EmailData] = Field(..., description="List of emails")
    total_count: int = Field(..., description="Total matching emails")
    returned_count: int = Field(..., description="Number of emails in this response")


class ErrorResponse(BaseModel):
    """Error response model."""
    error: str = Field(..., description="Human-readable error message")
    error_code: Optional[str] = Field(None, description="Machine-readable error code")
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())
    request_id: Optional[str] = Field(None, description="Request ID for debugging")
    details: Optional[dict] = Field(None, description="Additional error details")


class HealthResponse(BaseModel):
    """Health check response."""
    status: str = Field(..., description="Health status")
    version: str = Field(..., description="Server version")
    timestamp: str = Field(default_factory=lambda: datetime.now().isoformat())


class AuthStatusResponse(BaseModel):
    """Authentication status response."""
    authenticated: bool = Field(..., description="Whether user is authenticated")
    email: Optional[str] = Field(None, description="Authenticated user's email")
    scopes: List[str] = Field(default_factory=list, description="OAuth scopes")
    token_expires_at: Optional[str] = Field(None, description="Token expiration time")


class AuthStartResponse(BaseModel):
    """Auth start response."""
    auth_url: str = Field(..., description="URL to visit for authentication")
    message: str = Field(..., description="Instructions for user")
