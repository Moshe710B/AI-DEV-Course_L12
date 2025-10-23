#!/usr/bin/env python3
"""
Manual OAuth authentication for MCP Server.

Use this script if you're having trouble with the web-based OAuth flow.
This works with Desktop App OAuth credentials and doesn't require redirect URI configuration.
"""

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
    print("=" * 60)
    print("MCP Server - Manual OAuth Authentication")
    print("=" * 60)
    print()

    # Find credentials file
    cred_files = glob(CRED_PATH)
    if not cred_files:
        print(f"❌ ERROR: No credentials file found")
        print(f"   Looking for: {CRED_PATH}")
        print()
        print("Please:")
        print("1. Go to Google Cloud Console")
        print("2. Create OAuth 2.0 credentials (Desktop app or Web application)")
        print("3. Download the JSON file")
        print("4. Place it in the Pri/ folder")
        print()
        return 1

    cred_file = cred_files[0]
    print(f"✓ Found credentials: {Path(cred_file).name}")
    print()

    # Create flow
    try:
        flow = InstalledAppFlow.from_client_secrets_file(
            cred_file,
            scopes=SCOPES
        )
    except Exception as e:
        print(f"❌ ERROR: Failed to create OAuth flow: {e}")
        print()
        print("Make sure your credentials file is valid JSON from Google Cloud Console")
        return 1

    # Run local server
    print("Starting local authentication server...")
    print()
    print("=" * 60)
    print("IMPORTANT:")
    print("  A browser window will open for authentication.")
    print("  If it doesn't open automatically, copy the URL that appears below.")
    print("  After you grant access, you can close the browser window.")
    print("=" * 60)
    print()

    try:
        creds = flow.run_local_server(
            port=0,  # Use random available port
            success_message='✓ Authentication successful! You can close this window and return to the terminal.',
            open_browser=True
        )
    except Exception as e:
        print(f"\n❌ ERROR: Authentication failed: {e}")
        print()
        print("Troubleshooting:")
        print("1. Make sure you granted access in the browser")
        print("2. Check your internet connection")
        print("3. Verify Gmail API is enabled in Google Cloud Console")
        print("4. Make sure your email is added as a test user")
        return 1

    # Save credentials
    token_path = Path(TOKEN_PATH)
    token_path.parent.mkdir(parents=True, exist_ok=True)

    try:
        with open(token_path, 'w') as token_file:
            token_file.write(creds.to_json())

        # Set restrictive permissions (Unix only)
        if os.name != 'nt':
            os.chmod(token_path, 0o600)

        print()
        print("=" * 60)
        print("✓ SUCCESS!")
        print("=" * 60)
        print(f"✓ Credentials saved to: {token_path}")
        print(f"✓ Authenticated as: {creds.token}")
        print()
        print("Next steps:")
        print("  1. Start the MCP server: python main.py")
        print("  2. Verify authentication: curl http://localhost:8000/auth/status")
        print("  3. Test email fetch: curl -X POST http://localhost:8000/fetch-emails \\")
        print("       -H 'Content-Type: application/json' \\")
        print("       -d '{\"max_results\": 5}'")
        print()
        print("=" * 60)
        return 0

    except Exception as e:
        print(f"\n❌ ERROR: Failed to save credentials: {e}")
        return 1

if __name__ == "__main__":
    exit(main())
