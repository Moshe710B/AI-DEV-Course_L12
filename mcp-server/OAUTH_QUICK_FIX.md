# Quick Fix for OAuth Error: "Missing required parameter: scope"

## The Problem

You're seeing this error when trying to authenticate:
```
Access blocked: Authorization Error
Missing required parameter: scope
Error 400: invalid_request
```

## Quick Solution (2 minutes)

### Option 1: Use Manual Authentication Script (RECOMMENDED - EASIEST)

This bypasses the web flow entirely and works with any OAuth client type.

```bash
# 1. Run the manual auth script
python manual_auth.py
```

This will:
- ✓ Open your browser automatically
- ✓ Handle the OAuth flow
- ✓ Save credentials to `Pri/token.json`
- ✓ Work with both Desktop App and Web Application credentials

Then:
```bash
# 2. Start MCP server
python main.py

# 3. Verify it worked
curl http://localhost:8000/auth/status
```

You should see `"authenticated": true`!

### Option 2: Fix OAuth Client Type in Google Cloud Console

If Option 1 doesn't work, or you want to use the web flow:

1. **Go to Google Cloud Console**: https://console.cloud.google.com/
2. **Navigate to**: APIs & Services > Credentials
3. **Check your OAuth 2.0 Client**:
   - Is it "Desktop app" or "Web application"?

4. **If it's Desktop app**: Either use Option 1 (manual_auth.py) OR create new Web application client
5. **If you create Web application**:
   - Click "Create Credentials" > "OAuth client ID"
   - Type: **Web application**
   - Name: MCP Server
   - Authorized redirect URIs: **EXACTLY** `http://localhost:8000/auth/callback`
   - Download JSON
   - Replace file in `Pri/` folder

6. **Restart server and try again**

## Why This Error Happens

The MCP server tries to use a web-based OAuth flow (with redirect URI), but:
- Your OAuth client might be "Desktop app" type (which doesn't support redirect URIs)
- OR the redirect URI in Google Cloud Console doesn't match `http://localhost:8000/auth/callback`

## Verification

After using either option:

```bash
# Check token file exists
ls Pri/token.json

# Check authentication status
curl http://localhost:8000/auth/status

# Test fetching emails
curl -X POST http://localhost:8000/fetch-emails \
  -H "Content-Type: application/json" \
  -d '{"max_results": 5}'
```

## What If Manual Auth Fails?

If `manual_auth.py` also fails, check:

1. **Gmail API enabled?**
   - Go to Google Cloud Console > APIs & Services > Library
   - Search "Gmail API"
   - Make sure it's ENABLED

2. **Test user added?**
   - Go to OAuth consent screen
   - Under "Test users", add your Gmail address
   - Click "Save"

3. **OAuth consent screen configured?**
   - Must have app name, support email, developer email
   - Save and try again

## Still Stuck?

Check the detailed troubleshooting guide:
- Read: [TROUBLESHOOTING_OAUTH.md](TROUBLESHOOTING_OAUTH.md)

Or check server logs:
```bash
tail -f logs/mcp_server.log
```

## TL;DR - Just Do This

```bash
# 1. Run manual auth (works 99% of the time)
python manual_auth.py

# 2. Grant access in browser when it opens

# 3. Start server
python main.py

# 4. Done! Test it:
curl http://localhost:8000/auth/status
```

That's it! 🎉
