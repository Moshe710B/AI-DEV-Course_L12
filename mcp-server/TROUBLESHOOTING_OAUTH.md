# OAuth Authentication Error: "Missing required parameter: scope"

## Problem

When trying to authenticate at Step 4, you're getting:
```
Access blocked: Authorization Error
Missing required parameter: scope
Error 400: invalid_request
```

## Root Cause

This error occurs because the redirect URI in your Google Cloud Console OAuth configuration doesn't match what the MCP server is using, or the OAuth client type is incorrect.

## Solution

### Step 1: Verify OAuth Client Type in Google Cloud Console

1. Go to [Google Cloud Console](https://console.cloud.google.com/)
2. Navigate to **APIs & Services** > **Credentials**
3. Find your OAuth 2.0 Client ID
4. **IMPORTANT**: The application type MUST be **"Web application"** NOT "Desktop app"
   - If it says "Desktop app", you need to create a new OAuth client

### Step 2: Create Correct OAuth Client (If Needed)

1. In Google Cloud Console > **APIs & Services** > **Credentials**
2. Click **"Create Credentials"** > **"OAuth client ID"**
3. **Application type**: Select **"Web application"**
4. **Name**: "MCP Server Web Client"
5. **Authorized redirect URIs**: Add **exactly** this URI:
   ```
   http://localhost:8000/auth/callback
   ```
6. Click **"Create"**
7. Download the JSON file
8. Replace the file in your `Pri/` folder

### Step 3: Restart MCP Server

```bash
# Stop the server (Ctrl+C)
# Restart it
python main.py
```

### Step 4: Try Authentication Again

```bash
curl http://localhost:8000/auth/start
```

## Why This Happens

### Desktop App vs Web Application

- **Desktop App**: Used for installed applications, uses special redirect URIs like `urn:ietf:wg:oauth:2.0:oob`
- **Web Application**: Used for web servers, requires explicit redirect URIs like `http://localhost:8000/auth/callback`

The MCP server is a **web server** running locally, so it needs "Web application" credentials.

## Alternative: Use Manual Flow (If Web Application Doesn't Work)

If you absolutely cannot use Web Application type, here's an alternative approach:

### Create a Simple Manual Auth Script

Create `manual_auth.py` in the mcp-server folder:

```python
#!/usr/bin/env python3
"""Manual OAuth authentication for MCP Server."""

import os
import json
from pathlib import Path
from glob import glob
from google_auth_oauthlib.flow import InstalledAppFlow

# Scopes
SCOPES = ['https://www.googleapis.com/auth/gmail.readonly']

# Paths
BASE_DIR = Path(__file__).parent
CRED_PATH = str(BASE_DIR / "Pri" / "client_secret_*.json")
TOKEN_PATH = str(BASE_DIR / "Pri" / "token.json")

def main():
    """Run manual authentication."""
    # Find credentials file
    cred_files = glob(CRED_PATH)
    if not cred_files:
        print(f"ERROR: No credentials file found at {CRED_PATH}")
        print("Please download OAuth credentials from Google Cloud Console")
        return

    cred_file = cred_files[0]
    print(f"Using credentials: {cred_file}")

    # Create flow
    flow = InstalledAppFlow.from_client_secrets_file(
        cred_file,
        scopes=SCOPES
    )

    # Run local server
    print("\nStarting local authentication server...")
    print("A browser window will open for authentication.")
    print("If it doesn't open automatically, copy the URL from below.\n")

    creds = flow.run_local_server(
        port=0,
        success_message='Authentication successful! You can close this window.',
        open_browser=True
    )

    # Save credentials
    token_path = Path(TOKEN_PATH)
    token_path.parent.mkdir(parents=True, exist_ok=True)

    with open(token_path, 'w') as token_file:
        token_file.write(creds.to_json())

    # Set permissions (Unix only)
    if os.name != 'nt':
        os.chmod(token_path, 0o600)

    print(f"\n✓ Credentials saved to: {token_path}")
    print("✓ You can now start the MCP server!")

if __name__ == "__main__":
    main()
```

### Run Manual Auth:

```bash
# Install dependencies if not already installed
pip install google-auth-oauthlib google-auth-httplib2

# Run the manual auth script
python manual_auth.py
```

This will:
1. Open a browser automatically
2. Use a random local port (so no redirect URI configuration needed)
3. Save the token to `Pri/token.json`
4. Then you can start the MCP server and it will use the existing token

## Verification Steps

After fixing:

1. **Check token file exists**:
   ```bash
   ls -la Pri/token.json
   ```

2. **Check auth status**:
   ```bash
   curl http://localhost:8000/auth/status
   ```

   Should show:
   ```json
   {
     "authenticated": true,
     "email": "your-email@gmail.com"
   }
   ```

3. **Test email fetch**:
   ```bash
   curl -X POST http://localhost:8000/fetch-emails \
     -H "Content-Type: application/json" \
     -d '{"max_results": 5}'
   ```

## Common Mistakes

### ❌ Wrong: Using Desktop App credentials with web server flow
- Creates the "missing scope" error
- Desktop apps use different OAuth flow

### ✓ Correct: Using Web Application credentials
- Application type: Web application
- Redirect URI: `http://localhost:8000/auth/callback`

### ❌ Wrong: Redirect URI mismatch
```
Google Cloud Console: http://localhost:8000/callback  ← Wrong path
MCP Server expects: http://localhost:8000/auth/callback ← Correct
```

### ✓ Correct: Exact match
```
Both places: http://localhost:8000/auth/callback
```

## Still Having Issues?

### Check OAuth Consent Screen

1. Go to Google Cloud Console > **APIs & Services** > **OAuth consent screen**
2. Make sure:
   - App name is set
   - User support email is set
   - Developer contact email is set
   - Your Gmail address is added as a test user (if app is in testing mode)

### Check Server Logs

```bash
# View MCP server logs
tail -f logs/mcp_server.log
```

Look for messages like:
- "Using credentials file: ..."
- "Generated authorization URL"
- "Scopes: ..."

### Enable Debug Logging

Edit `.env`:
```
LOG_LEVEL=DEBUG
```

Restart server and try again.

## Summary

**Quick Fix Checklist:**
- [ ] OAuth client type is "Web application" (NOT Desktop app)
- [ ] Redirect URI is exactly: `http://localhost:8000/auth/callback`
- [ ] Downloaded new JSON credentials file
- [ ] Placed in `Pri/` folder
- [ ] Restarted MCP server
- [ ] Gmail API is enabled in Google Cloud project
- [ ] Your email is added as test user (if app in testing)

If all else fails, use the `manual_auth.py` script approach above!
