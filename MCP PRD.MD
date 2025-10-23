# Product Requirements Document: MCP (My Control Plane) Server

## 1. Overview

This document describes the requirements for the **MCP Server**, a local web server that acts as a secure backend for the AI Gmail Assistant Agent. Its primary purpose is to manage Gmail API authentication and data fetching, abstracting these complexities away from the agent. The MCP server implements the **Model Context Protocol (MCP)** to provide a standardized interface for AI agents to interact with Gmail services.

## 2. Goals

### Primary Goal
To securely manage the Google OAuth2 flow and API credentials, ensuring that sensitive tokens are never handled directly by the agent, thereby maintaining a clear separation of concerns between user interaction and credential management.

### Secondary Goals
- **Simplicity**: Provide a simple, stable REST API for the agent to request data from Gmail
- **Security**: Ensure all credential handling is isolated from the agent layer
- **Reliability**: Handle token refresh and API errors gracefully
- **Maintainability**: Create a clean, well-documented codebase that's easy to extend

## 3. Architecture

### System Design
The MCP Server operates as a **lightweight web server running locally** on the user's machine (e.g., `localhost:8000`), serving as the bridge between the AI agent and the Gmail API.

### Key Architectural Components
```
AI Agent → HTTP Request → MCP Server → OAuth2 Handler → Gmail API
                              ↓              ↓
                         API Router    Token Manager
                              ↓              ↓
                         Response     Credential Storage
                         Formatter    (oauth2.json, token.json)
                              ↓
                         HTTP Response → AI Agent
```

### Data Flow
1. **Credential Storage**:
   - Reads `oauth2.json` (client credentials) from the `Pri/` folder
   - Stores `token.json` (access/refresh tokens) locally
   - Handles token refresh automatically when expired

2. **Request Processing**:
   - Receives JSON request from agent via REST API
   - Validates and parses query parameters
   - Constructs Gmail API query
   - Executes authenticated request to Gmail API

3. **Response Handling**:
   - Parses Gmail API response
   - Extracts relevant fields (Date, From, Subject, Snippet)
   - Returns structured JSON to agent

## 4. Features

### 4.1 OAuth2 2.0 Handler

**Responsibilities:**
- **Initial Authorization**: Initiate OAuth2 consent flow if valid `token.json` is not found
- **Token Exchange**: Handle the callback from Google's authorization server to exchange the authorization code for an access token
- **Secure Storage**: Securely store and manage `token.json` with proper file permissions
- **Auto-Refresh**: Automatically refresh expired tokens using the refresh token
- **Error Recovery**: Handle authentication errors and guide re-authentication when necessary

**Implementation Details:**
- Use Google's official OAuth2 library for Python
- Store tokens with restricted file permissions (readable only by server process)
- Provide a `/auth/status` endpoint to check authentication state
- Provide a `/auth/start` endpoint to initiate OAuth flow
- Provide a `/auth/callback` endpoint to handle OAuth redirect
- Log authentication events for debugging

**OAuth Flow:**
```
1. Server starts → Checks for token.json
2. If missing → Initiates OAuth consent flow
3. User grants permission → Google redirects to callback URL
4. Server exchanges code for token → Stores token.json
5. Subsequent requests → Use stored token (auto-refresh if expired)
```

### 4.2 Gmail API Proxy

**Primary Endpoint: POST /fetch-emails**

**Purpose**: Accept query criteria from the agent, fetch matching emails from Gmail API, and return structured results.

**Request Validation**:
- Validate JSON structure
- Sanitize inputs to prevent injection attacks
- Apply reasonable limits (e.g., max 100 results per query)
- Validate date formats and ranges

**Query Building**:
- Construct Gmail API query strings from structured parameters
- Support combinations of filters (sender AND keywords AND date_range)
- Handle Gmail-specific search syntax automatically
- Apply sensible defaults when optional parameters are missing

**Response Formatting**:
- Extract key fields from Gmail message objects
- Format dates consistently (ISO 8601)
- Decode email addresses and names properly
- Truncate snippets to reasonable length (150 characters)
- Handle missing fields gracefully

**Gmail API Query Mapping**:
```python
# Example: User request to Gmail API query
{
  "sender": "john@example.com",
  "keywords": "invoice",
  "date_range": {"start": "2024-01-01", "end": "2024-01-31"}
}
→ Gmail API query: "from:john@example.com subject:invoice after:2024/01/01 before:2024/01/31"
```

### 4.3 Credential Management

**Security Principles**:
- **Isolation**: All file I/O related to `oauth2.json` and `token.json` is handled exclusively by the server
- **No Exposure**: Credentials must NEVER be exposed in API responses or logs
- **Local Only**: Server binds only to `127.0.0.1` (not `0.0.0.0`)
- **Path Protection**: Use environment variables for credential file paths to avoid hardcoding

**File Management**:
- **oauth2.json**: Read-only access, stored in `Pri/` folder (git-ignored)
- **token.json**: Read-write access, created after first auth, stored securely
- **Error Handling**: Graceful handling of missing or corrupted credential files

**Environment Variables**:
```
OAUTH2_CREDENTIALS_PATH=./Pri/oauth2.json  # Path to client credentials
TOKEN_STORAGE_PATH=./Pri/token.json        # Path to store access tokens
```

### 4.4 Health and Status Endpoints

**GET /health**
- **Purpose**: Check if server is running and responsive
- **Response**: `{"status": "ok", "timestamp": "2024-01-15T10:30:00Z"}`

**GET /auth/status**
- **Purpose**: Check authentication status without exposing credentials
- **Response**:
  ```json
  {
    "authenticated": true,
    "email": "user@example.com",
    "expires_in": 3600
  }
  ```

## 5. Technical Requirements

### 5.1 Technology Stack
- **Language**: Python 3.8+
- **Framework**: **FastAPI** (recommended) or Flask
  - FastAPI chosen for: automatic validation, OpenAPI docs, async support, better performance
- **Google API Client**: Official `google-auth` and `google-api-python-client` libraries
- **Server**: Uvicorn (ASGI server for FastAPI)

### 5.2 Security Requirements
- **Local Access Only**: Server binds to `127.0.0.1` only (not accessible from network)
- **Credential Protection**:
  - Credentials never included in API responses
  - Token files have restricted permissions (600 or equivalent on Windows)
  - No logging of sensitive data (tokens, credentials)
- **Input Validation**: All inputs validated and sanitized before use
- **CORS**: Disabled or restricted to localhost only
- **Rate Limiting**: Implement basic rate limiting to prevent abuse

### 5.3 Dependencies (requirements.txt)
```
fastapi>=0.104.0
uvicorn[standard]>=0.24.0
google-auth>=2.23.0
google-auth-oauthlib>=1.1.0
google-auth-httplib2>=0.1.1
google-api-python-client>=2.100.0
pydantic>=2.4.0
python-dotenv>=1.0.0
```

### 5.4 Performance Requirements
- **Response Time**: 90% of requests completed within 2 seconds
- **Throughput**: Handle at least 10 requests per minute
- **Memory**: Operate within 100MB RAM under normal load
- **Startup Time**: Server ready within 5 seconds of launch

## 6. API Endpoint Definitions

### 6.1 POST /fetch-emails

**Description**: Fetch emails from Gmail based on filter criteria

**Request Headers**:
```
Content-Type: application/json
```

**Request Body Schema**:
```json
{
  "sender": "user@example.com",          // Optional: filter by sender email
  "keywords": "report",                  // Optional: search keywords in subject/body
  "date_range": {                        // Optional: filter by date range
    "start": "YYYY-MM-DD",               // ISO 8601 date format
    "end": "YYYY-MM-DD"                  // ISO 8601 date format
  },
  "max_results": 50                      // Optional: max emails to return (default: 50, max: 100)
}
```

**Success Response (200 OK)**:
```json
{
  "emails": [
    {
      "id": "msg_12345",                 // Gmail message ID
      "date": "2024-01-15T09:30:00Z",    // ISO 8601 timestamp
      "from": "sender@example.com",       // Sender email address
      "from_name": "John Doe",            // Sender display name
      "subject": "Monthly Report",        // Email subject
      "snippet": "Here is the monthly report for January..."  // First 150 chars
    }
  ],
  "total_count": 25,                     // Total number of matching emails
  "returned_count": 25                   // Number of emails in this response
}
```

**Error Responses**:

**400 Bad Request** (Invalid input):
```json
{
  "error": "Invalid date format. Expected YYYY-MM-DD.",
  "details": {
    "field": "date_range.start",
    "received": "01-15-2024"
  }
}
```

**401 Unauthorized** (Not authenticated):
```json
{
  "error": "Gmail authentication required. Please authenticate at /auth/start"
}
```

**500 Internal Server Error** (Server-side issue):
```json
{
  "error": "Failed to fetch emails from Gmail API",
  "details": "Rate limit exceeded. Please try again in 60 seconds."
}
```

### 6.2 GET /auth/start

**Description**: Initiate OAuth2 authentication flow

**Response (200 OK)**:
```json
{
  "auth_url": "https://accounts.google.com/o/oauth2/auth?...",
  "message": "Please visit the auth_url to grant Gmail access"
}
```

### 6.3 GET /auth/callback

**Description**: OAuth2 callback endpoint (handles redirect from Google)

**Query Parameters**:
- `code`: Authorization code from Google
- `state`: CSRF protection token

**Response**: Redirect to success page or return JSON status

### 6.4 GET /auth/status

**Description**: Check current authentication status

**Response (200 OK)**:
```json
{
  "authenticated": true,
  "email": "user@gmail.com",
  "scopes": ["https://www.googleapis.com/auth/gmail.readonly"],
  "token_expires_at": "2024-01-15T12:00:00Z"
}
```

### 6.5 GET /health

**Description**: Health check endpoint

**Response (200 OK)**:
```json
{
  "status": "ok",
  "version": "1.0.0",
  "timestamp": "2024-01-15T10:30:00Z"
}
```

## 7. Error Handling and Logging

### 7.1 Error Handling Strategy
- **Graceful Degradation**: Never crash; always return proper HTTP status and error message
- **User-Friendly Messages**: Translate technical errors into actionable messages
- **Error Categories**:
  - **Authentication Errors** (401): Guide user to re-authenticate
  - **Validation Errors** (400): Explain what's wrong with the input
  - **Rate Limit Errors** (429): Inform about retry timing
  - **Server Errors** (500): Generic message without exposing internals

### 7.2 Logging Requirements
- **Log Levels**: DEBUG, INFO, WARNING, ERROR
- **Log Format**: Structured JSON logs with timestamps
- **What to Log**:
  - ✅ Request timestamps and endpoints
  - ✅ Response status codes
  - ✅ Error messages and stack traces
  - ✅ Authentication events (success/failure)
  - ❌ **NEVER log**: Tokens, credentials, email content
- **Log Rotation**: Implement daily rotation with 7-day retention
- **Log Location**: `./logs/mcp_server.log`

### 7.3 Error Response Template
```python
{
  "error": "Human-readable error message",
  "error_code": "GMAIL_AUTH_FAILED",      # Machine-readable code
  "timestamp": "2024-01-15T10:30:00Z",
  "request_id": "req_abc123",              # For debugging
  "details": {}                            # Optional additional context
}
```

## 8. Gmail API Integration

### 8.1 Required OAuth Scopes
```python
SCOPES = [
    'https://www.googleapis.com/auth/gmail.readonly'  # Read-only access to Gmail
]
```

### 8.2 Gmail API Usage
- **Service**: Gmail API v1
- **Primary Methods**:
  - `users().messages().list()`: Fetch message IDs matching query
  - `users().messages().get()`: Fetch full message details
  - `users().getProfile()`: Get user email address

### 8.3 Query Construction
Convert structured filters to Gmail search syntax:

| Filter | Gmail Query Syntax |
|--------|-------------------|
| Sender | `from:user@example.com` |
| Keywords | `subject:keyword` or `keyword` (searches body too) |
| Date Range (after) | `after:YYYY/MM/DD` |
| Date Range (before) | `before:YYYY/MM/DD` |
| Combination | Separate with spaces (implicit AND) |

**Example**:
```python
filters = {
  "sender": "boss@company.com",
  "keywords": "report",
  "date_range": {"start": "2024-01-01", "end": "2024-01-31"}
}
# → Gmail query: "from:boss@company.com subject:report after:2024/01/01 before:2024/01/31"
```

### 8.4 Response Processing
Extract and normalize data from Gmail API response:
```python
# Gmail API returns complex structure
{
  "messages": [
    {
      "id": "msg_id",
      "threadId": "thread_id",
      "payload": {
        "headers": [...],  # Extract From, Subject, Date from here
        "snippet": "..."   # Use directly
      }
    }
  ]
}

# MCP server simplifies to:
{
  "emails": [
    {
      "id": "msg_id",
      "date": "2024-01-15T09:30:00Z",
      "from": "sender@example.com",
      "from_name": "John Doe",
      "subject": "Email Subject",
      "snippet": "Email preview..."
    }
  ]
}
```

## 9. Configuration and Deployment

### 9.1 Environment Configuration
Create `.env` file for configuration:
```bash
# Server Configuration
SERVER_HOST=127.0.0.1
SERVER_PORT=8000
SERVER_RELOAD=false  # Set to true for development

# Credential Paths
OAUTH2_CREDENTIALS_PATH=./Pri/client_secret_*.json
TOKEN_STORAGE_PATH=./Pri/token.json

# Gmail API Settings
GMAIL_MAX_RESULTS=100
GMAIL_TIMEOUT_SECONDS=30

# Logging
LOG_LEVEL=INFO
LOG_FILE=./logs/mcp_server.log
```

### 9.2 Running the Server
**Development**:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

**Production** (local):
```bash
uvicorn main:app --host 127.0.0.1 --port 8000 --workers 1
```

### 9.3 Project Structure
```
mcp-server/
├── main.py                 # FastAPI application entry point
├── requirements.txt        # Python dependencies
├── .env                    # Environment variables (git-ignored)
├── .gitignore             # Git ignore file
├── Pri/                    # Credentials folder (git-ignored)
│   ├── oauth2.json        # OAuth2 client credentials
│   └── token.json         # Access/refresh tokens (auto-generated)
├── app/
│   ├── __init__.py
│   ├── auth.py            # OAuth2 authentication module
│   ├── gmail_service.py   # Gmail API wrapper
│   ├── models.py          # Pydantic models for request/response
│   ├── routers.py         # API endpoint definitions
│   └── utils.py           # Helper functions
├── logs/                   # Log files (git-ignored)
└── tests/                  # Unit and integration tests
    ├── test_auth.py
    ├── test_gmail_service.py
    └── test_api.py
```

## 10. Testing Requirements

### 10.1 Unit Tests
- **OAuth Module**: Test token loading, refresh, and error handling
- **Gmail Service**: Test query construction and response parsing (with mocks)
- **API Endpoints**: Test validation, error responses, and success scenarios
- **Credential Management**: Test secure loading and storage

### 10.2 Integration Tests
- **OAuth Flow**: Test full authentication flow (with test account)
- **Gmail API**: Test actual API calls with test Gmail account
- **End-to-End**: Test agent → MCP server → Gmail API flow

### 10.3 Security Tests
- **Credential Exposure**: Verify tokens never appear in responses or logs
- **Input Validation**: Test SQL injection, XSS, path traversal attempts
- **Access Control**: Verify server is not accessible from network
- **File Permissions**: Verify token files have restricted permissions

## 11. Monitoring and Maintenance

### 11.1 Health Monitoring
- **Endpoint**: `/health` should be checked periodically
- **Metrics to Track**:
  - Request count and success rate
  - Average response time
  - Authentication failures
  - Gmail API quota usage

### 11.2 Token Management
- **Automatic Refresh**: Implemented in OAuth handler
- **Expiration Monitoring**: Log warnings when token nears expiration
- **Re-authentication**: Guide user through re-auth if refresh fails

### 11.3 Maintenance Tasks
- **Log Rotation**: Automatic daily rotation
- **Token Cleanup**: Remove expired tokens older than 30 days
- **Dependency Updates**: Regular security updates for Python packages

## 12. Security Considerations

### 12.1 Threat Model
- **Local Access Only**: No remote threats as server binds to localhost
- **Credential Theft**: Mitigated by file permissions and .gitignore
- **Malicious Agent**: Agent cannot extract credentials through API
- **Man-in-the-Middle**: Not applicable for localhost communication

### 12.2 Security Best Practices
1. **Never commit credentials**: Use `.gitignore` for `Pri/` folder
2. **Restrict file permissions**: Token files should be user-readable only
3. **Validate all inputs**: Prevent injection attacks
4. **Log securely**: Never log sensitive data
5. **Use HTTPS for OAuth**: Gmail API OAuth uses HTTPS by default
6. **Environment variables**: Use for configuration, not hardcoded paths

## 13. Future Enhancements

### Phase 2 Features
- **Caching**: Cache Gmail API responses for repeated queries
- **Webhooks**: Support Gmail push notifications for real-time updates
- **Batch Operations**: Support multiple simultaneous queries
- **Advanced Filters**: Support for labels, attachments, importance
- **WebSocket Support**: Real-time communication with agent

### Phase 3 Features
- **Multi-User Support**: Handle multiple Gmail accounts
- **Write Operations**: Support email sending, archiving, labeling
- **Analytics Endpoint**: Provide email statistics and insights
- **Rate Limiting**: Sophisticated rate limiting and quota management
- **Remote Access**: Optional secure remote access with authentication

## 14. Success Metrics

- **Reliability**: 99%+ uptime during active use
- **Performance**: <2s response time for 95% of queries
- **Security**: Zero credential exposure incidents
- **Error Rate**: <1% of requests result in server errors
- **Token Management**: Automatic refresh success rate >99%

## 15. Deliverables

1. **Source Code**: Complete MCP server implementation
2. **requirements.txt**: All Python dependencies with pinned versions
3. **README.md**: Setup, configuration, and usage documentation
4. **API Documentation**: OpenAPI/Swagger docs (auto-generated by FastAPI)
5. **Tests**: Comprehensive test suite with >80% coverage
6. **.env.example**: Template for environment configuration
7. **.gitignore**: Proper exclusions for credentials, tokens, logs
8. **Deployment Guide**: Instructions for running in local environment

## 16. Implementation Tasks

The implementation follows the tasks outlined in [MCP Server Tasks.json](MCP Server Tasks.json):

1. Set up server project structure
2. Implement Gmail OAuth2 module
3. Build Gmail service wrapper
4. Develop `/fetch-emails` API endpoint
5. Implement secure credential loading
6. Add logging and error handling
7. Configure server to run locally

## 17. Improvements and Corrections from Original PRD

### Major Additions
- **Comprehensive API Documentation**: Detailed request/response schemas with examples
- **Security Section**: Threat model, security best practices, and file permissions
- **Error Handling Strategy**: Detailed error categorization and response templates
- **Logging Requirements**: What to log and what NOT to log
- **Configuration Management**: Environment variables and `.env` file usage
- **Project Structure**: Recommended file organization
- **Testing Requirements**: Unit, integration, and security tests
- **Health Monitoring**: Status endpoints and monitoring metrics
- **Gmail API Integration Details**: Query syntax mapping and response processing
- **Future Roadmap**: Clear phases for enhancements

### Corrections
- **OAuth2 2.0 → OAuth 2.0**: Corrected version number
- **Framework Recommendation**: Explicit recommendation of FastAPI over Flask with reasoning
- **Token File Management**: Added token.json auto-refresh and expiration handling
- **Deployment Instructions**: Added specific commands for running the server

### Enhancements
- **API Endpoints Expanded**: Added health, auth status, and callback endpoints
- **Error Responses**: More comprehensive error response examples
- **Security Hardening**: File permissions, input validation, and logging security
- **Performance Metrics**: Specific performance targets
- **Architecture Diagram**: Visual representation of data flow
- **Configuration Examples**: Real-world .env configuration template
- **Success Criteria**: Measurable metrics for success
