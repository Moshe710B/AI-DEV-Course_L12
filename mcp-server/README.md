# MCP Server - Model Context Protocol Server for Gmail API

A secure, local web server that manages Gmail API authentication and data fetching, providing a backend for AI agents to access Gmail data without handling OAuth credentials directly.

## Overview

The MCP (My Control Plane) Server acts as a bridge between AI agents and the Gmail API. It handles all authentication complexity and credential management, exposing a simple REST API for querying Gmail inboxes.

## Features

- **OAuth2 2.0 Authentication**: Secure Gmail API authentication with automatic token refresh
- **Gmail API Proxy**: Fetch emails with filters (sender, keywords, date range)
- **Credential Isolation**: Credentials never exposed in API responses
- **Health Monitoring**: Health check and auth status endpoints
- **Security First**: Binds only to localhost, no network exposure
- **Auto-Generated Docs**: OpenAPI/Swagger documentation at `/docs`
- **Logging**: Comprehensive logging with rotation

## Architecture

```
AI Agent → HTTP Request → MCP Server → OAuth2 Handler → Gmail API
                              ↓              ↓
                         API Router    Token Manager
                              ↓              ↓
                         Response     Credential Storage
                         Formatter    (oauth2.json, token.json)
```

## Requirements

- Python 3.8 or higher
- Google Cloud Project with Gmail API enabled
- OAuth 2.0 credentials (downloaded from Google Cloud Console)

## Installation

### 1. Clone or Download the Project

```bash
cd mcp-server
```

### 2. Create Virtual Environment

```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
# On Windows:
venv\Scripts\activate

# On macOS/Linux:
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Setup Google OAuth2 Credentials

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Create a new project or select existing one
3. Enable Gmail API for your project
4. Create OAuth 2.0 credentials (OAuth client ID)
   - Application type: Desktop app
   - Download the JSON file
5. Rename it to something like `client_secret_xxx.json`
6. Place it in the `Pri/` folder (will be created automatically)

```bash
# Create Pri directory
mkdir Pri

# Move your credentials file
# Example: mv ~/Downloads/client_secret_*.json ./Pri/
```

### 5. Configure Environment Variables

```bash
# Copy example file
cp .env.example .env

# Edit .env if needed (default values work for most cases)
```

Default configuration:
```bash
SERVER_HOST=127.0.0.1
SERVER_PORT=8000
OAUTH2_CREDENTIALS_PATH=./Pri/client_secret_*.json
TOKEN_STORAGE_PATH=./Pri/token.json
```

## Usage

### Starting the Server

```bash
# Make sure virtual environment is activated
python main.py
```

Or using uvicorn directly:

```bash
uvicorn main:app --host 127.0.0.1 --port 8000
```

You should see:
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000
```

### First-Time Authentication

1. **Check server is running**:
   ```bash
   curl http://localhost:8000/health
   ```

2. **Start OAuth flow**:
   ```bash
   curl http://localhost:8000/auth/start
   ```

   Response will include an `auth_url`. Copy and paste it into your browser.

3. **Grant permissions**:
   - Sign in with your Google account
   - Grant Gmail read-only access
   - You'll be redirected back to the callback URL

4. **Verify authentication**:
   ```bash
   curl http://localhost:8000/auth/status
   ```

   Should show `"authenticated": true`

## API Endpoints

### Health Check

```bash
GET /health
```

**Response**:
```json
{
  "status": "ok",
  "version": "1.0.0",
  "timestamp": "2024-01-21T10:30:00Z"
}
```

### Authentication Status

```bash
GET /auth/status
```

**Response** (authenticated):
```json
{
  "authenticated": true,
  "email": "user@gmail.com",
  "scopes": ["https://www.googleapis.com/auth/gmail.readonly"],
  "token_expires_at": "2024-01-21T12:00:00Z"
}
```

### Start Authentication

```bash
GET /auth/start
```

**Response**:
```json
{
  "auth_url": "https://accounts.google.com/o/oauth2/auth?...",
  "message": "Please visit the auth_url to grant Gmail access"
}
```

### Fetch Emails

```bash
POST /fetch-emails
Content-Type: application/json

{
  "sender": "john@example.com",
  "keywords": "meeting",
  "date_range": {
    "start": "2024-01-01",
    "end": "2024-01-31"
  },
  "max_results": 50
}
```

**Request Parameters**:
- `sender` (optional): Filter by sender email
- `keywords` (optional): Search keywords in subject/body
- `date_range` (optional): Object with `start` and `end` dates (YYYY-MM-DD)
- `max_results` (optional): Max emails to return (1-100, default 50)

**Response**:
```json
{
  "emails": [
    {
      "id": "msg_12345",
      "date": "2024-01-15T09:30:00Z",
      "from": "john@example.com",
      "from_name": "John Doe",
      "subject": "Meeting Tomorrow",
      "snippet": "Hi, don't forget about tomorrow's meeting..."
    }
  ],
  "total_count": 25,
  "returned_count": 25
}
```

## API Documentation

Once the server is running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `SERVER_HOST` | Server bind address | `127.0.0.1` |
| `SERVER_PORT` | Server port | `8000` |
| `SERVER_RELOAD` | Auto-reload on code changes | `false` |
| `OAUTH2_CREDENTIALS_PATH` | Path to OAuth2 credentials | `./Pri/client_secret_*.json` |
| `TOKEN_STORAGE_PATH` | Path to store tokens | `./Pri/token.json` |
| `GMAIL_MAX_RESULTS` | Max results per query | `100` |
| `GMAIL_TIMEOUT_SECONDS` | Gmail API timeout | `30` |
| `LOG_LEVEL` | Logging level | `INFO` |
| `LOG_FILE` | Log file path | `./logs/mcp_server.log` |

## Security

### Credential Protection
- **Never commit credentials**: `Pri/` folder is git-ignored
- **Localhost only**: Server binds to `127.0.0.1` (not accessible from network)
- **Token security**: Access tokens stored with restricted permissions
- **No exposure**: Credentials never included in API responses or logs

### File Permissions

On Unix-like systems, token files are automatically set to `600` (owner read/write only).

## Troubleshooting

### "OAuth2 credentials file not found"

**Problem**: Server can't find `client_secret_*.json`

**Solution**:
1. Download OAuth credentials from Google Cloud Console
2. Place in `Pri/` folder
3. Ensure filename matches pattern `client_secret_*.json`

### "Failed to refresh credentials"

**Problem**: Token expired and refresh failed

**Solution**:
1. Delete `Pri/token.json`
2. Restart server
3. Re-authenticate via `/auth/start`

### "Cannot connect to MCP server" (from agent)

**Problem**: MCP server not running

**Solution**:
1. Start MCP server: `python main.py`
2. Verify it's running: `curl http://localhost:8000/health`
3. Check logs: `tail -f logs/mcp_server.log`

### "Gmail authentication required"

**Problem**: Not authenticated or token expired

**Solution**:
1. Visit: http://localhost:8000/auth/start
2. Copy the `auth_url` and open in browser
3. Complete OAuth flow
4. Verify: `curl http://localhost:8000/auth/status`

## Logging

Logs are written to:
- **Console**: Real-time output
- **File**: `./logs/mcp_server.log` (rotated daily, 7-day retention)

View logs:
```bash
# Real-time
tail -f logs/mcp_server.log

# Last 100 lines
tail -n 100 logs/mcp_server.log
```

## Project Structure

```
mcp-server/
├── main.py                 # FastAPI application entry point
├── requirements.txt        # Python dependencies
├── .env.example           # Environment variable template
├── .gitignore            # Git ignore file
├── Pri/                   # Credentials folder (git-ignored)
│   ├── client_secret_*.json  # OAuth2 client credentials
│   └── token.json            # Access/refresh tokens (auto-generated)
├── app/
│   ├── __init__.py
│   ├── auth.py           # OAuth2 authentication module
│   ├── gmail_service.py  # Gmail API wrapper
│   ├── models.py         # Pydantic request/response models
│   ├── routers.py        # API endpoint definitions
│   ├── config.py         # Configuration management
│   └── utils.py          # Utility functions (logging, etc.)
├── logs/                  # Log files (auto-created, git-ignored)
└── tests/                 # Unit and integration tests
```

## Development

### Running Tests

```bash
pytest tests/ -v
```

### Running with Auto-Reload

```bash
uvicorn main:app --reload --host 127.0.0.1 --port 8000
```

## Gmail API Query Syntax

The server converts structured filters to Gmail search syntax:

| Filter | Gmail Query |
|--------|-------------|
| `sender: "john@example.com"` | `from:john@example.com` |
| `keywords: "invoice"` | `subject:invoice` |
| `date_range: {start: "2024-01-01", end: "2024-01-31"}` | `after:2024/01/01 before:2024/01/31` |

Filters are combined with implicit AND.

## Performance

- **Response Time**: 90% of requests < 2 seconds
- **Memory Usage**: ~100MB under normal load
- **Startup Time**: < 5 seconds

## Limitations

- **Local Only**: Server must run on same machine as agent
- **Read-Only**: Only Gmail readonly scope (cannot send/modify emails)
- **Rate Limits**: Subject to Gmail API quotas
- **Single User**: Designed for single Gmail account

## Future Enhancements

### Phase 2
- Multiple Gmail account support
- Email sending and modification
- Webhook support for real-time updates
- Response caching

### Phase 3
- Remote access with authentication
- Advanced rate limiting
- Email analytics endpoint
- WebSocket support

## License

Educational project - see course materials for licensing.

## Support

For issues:
1. Check logs: `logs/mcp_server.log`
2. Verify credentials in `Pri/` folder
3. Check API documentation: http://localhost:8000/docs
4. Review troubleshooting section above

## Acknowledgments

Built with:
- FastAPI for web framework
- Google API Client for Gmail API
- Pydantic for data validation
- Uvicorn for ASGI server

---

**Note**: This server is designed to run locally only. Never expose it to the internet without proper authentication and security measures.
