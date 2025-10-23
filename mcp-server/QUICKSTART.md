 # MCP Server - Quick Start Guide

Get your MCP Server running in 10 minutes!

## Prerequisites

- Python 3.8+ installed
- Google account with Gmail
- Google Cloud Project (free tier is fine)

## Step 1: Get Google OAuth Credentials (5 min)

### 1.1 Create Google Cloud Project

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Click "Create Project" or select existing project
3. Name it (e.g., "Gmail MCP Server")
4. Click "Create"

### 1.2 Enable Gmail API

1. In the project, go to "APIs & Services" > "Library"
2. Search for "Gmail API"
3. Click "Gmail API"
4. Click "Enable"

### 1.3 Create OAuth Credentials

1. Go to "APIs & Services" > "Credentials"
2. Click "Create Credentials" > "OAuth client ID"
3. If prompted, configure OAuth consent screen:
   - User Type: External
   - App name: "Gmail MCP Server"
   - User support email: your email
   - Developer contact: your email
   - Click "Save and Continue"
   - Scopes: Skip for now
   - Test users: Add your Gmail address
   - Click "Save and Continue"
4. Back to Create OAuth client ID:
   - Application type: **Desktop app**
   - Name: "MCP Server Client"
   - Click "Create"
5. **Download the JSON file**
6. Rename it to `client_secret_xxx.json` (keep the xxx part)

## Step 2: Setup MCP Server (3 min)

### 2.1 Install Dependencies

```bash
# Navigate to mcp-server directory
cd mcp-server

# Create virtual environment
python -m venv venv

# Activate virtual environment
# Windows:
venv\Scripts\activate
# macOS/Linux:
source venv/bin/activate

# Install dependencies
pip install -r requirements.txt
```

### 2.2 Place Credentials

```bash
# Create Pri directory
mkdir Pri

# Move your downloaded credentials file to Pri/
# Example (adjust path to your download location):
# Windows:
move %USERPROFILE%\Downloads\client_secret_*.json Pri\
# macOS/Linux:
mv ~/Downloads/client_secret_*.json Pri/
```

### 2.3 Create Environment File

```bash
# Copy example
cp .env.example .env

# Default values are fine, no need to edit unless you want to change port
```

## Step 3: Start Server (1 min)

```bash
python main.py
```

You should see:
```
INFO:     Started server process
INFO:     Uvicorn running on http://127.0.0.1:8000
```

## Step 4: Authenticate with Gmail (2 min)

### 4.1 Get Authentication URL

Open a new terminal and run:
```bash
curl http://localhost:8000/auth/start
```

You'll get a response with an `auth_url`. Copy the entire URL.

### 4.2 Complete OAuth Flow

1. Paste the URL in your browser
2. Sign in with your Google account
3. You'll see a warning "Google hasn't verified this app"
   - Click "Advanced"
   - Click "Go to Gmail MCP Server (unsafe)"
   - (This is safe - it's your own app!)
4. Click "Allow" to grant permissions
5. You'll see a success message

### 4.3 Verify Authentication

```bash
curl http://localhost:8000/auth/status
```

Should show:
```json
{
  "authenticated": true,
  "email": "your-email@gmail.com",
  ...
}
```

## Step 5: Test Email Fetch (1 min)

```bash
curl -X POST http://localhost:8000/fetch-emails \
  -H "Content-Type: application/json" \
  -d '{
    "max_results": 5
  }'
```

You should see your recent emails!

## Quick Reference

### Start Server
```bash
cd mcp-server
venv\Scripts\activate  # or: source venv/bin/activate
python main.py
```

### Check Health
```bash
curl http://localhost:8000/health
```

### Check Auth Status
```bash
curl http://localhost:8000/auth/status
```

### Fetch Emails Examples

**Last 10 emails:**
```bash
curl -X POST http://localhost:8000/fetch-emails \
  -H "Content-Type: application/json" \
  -d '{"max_results": 10}'
```

**From specific sender:**
```bash
curl -X POST http://localhost:8000/fetch-emails \
  -H "Content-Type: application/json" \
  -d '{
    "sender": "john@example.com",
    "max_results": 20
  }'
```

**With keywords:**
```bash
curl -X POST http://localhost:8000/fetch-emails \
  -H "Content-Type: application/json" \
  -d '{
    "keywords": "meeting",
    "max_results": 15
  }'
```

**Date range:**
```bash
curl -X POST http://localhost:8000/fetch-emails \
  -H "Content-Type: application/json" \
  -d '{
    "date_range": {
      "start": "2024-01-01",
      "end": "2024-01-31"
    },
    "max_results": 50
  }'
```

**Combined filters:**
```bash
curl -X POST http://localhost:8000/fetch-emails \
  -H "Content-Type: application/json" \
  -d '{
    "sender": "boss@company.com",
    "keywords": "report",
    "date_range": {
      "start": "2024-01-15",
      "end": "2024-01-21"
    },
    "max_results": 25
  }'
```

## Troubleshooting

### "OAuth2 credentials file not found"
- Make sure `client_secret_*.json` is in `Pri/` folder
- Check the filename starts with `client_secret_`

### "Gmail authentication required"
- Run the auth flow again: `/auth/start`
- Make sure you completed the browser authentication
- Check: `curl http://localhost:8000/auth/status`

### "Cannot connect"
- Make sure server is running: `python main.py`
- Check it's on port 8000: `curl http://localhost:8000/health`

### Server won't start
- Activate virtual environment first
- Install dependencies: `pip install -r requirements.txt`
- Check Python version: `python --version` (need 3.8+)

## Next Steps

1. Try the interactive API docs: http://localhost:8000/docs
2. Test with the Gmail Agent (see gmail-agent folder)
3. Read full documentation in [README.md](README.md)

## API Documentation

Once running, visit:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

Happy emailing! 🎉
