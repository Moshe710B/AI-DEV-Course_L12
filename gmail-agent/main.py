#!/usr/bin/env python3
"""
Gmail Assistant Agent - Main Entry Point

A conversational AI agent for querying Gmail inbox using natural language.
Communicates with local MCP server for secure Gmail API access.
"""

import sys
import os

# Add app directory to path
sys.path.insert(0, os.path.dirname(__file__))

from app.agent import run_agent


def main():
    """Main entry point for the Gmail Assistant Agent."""
    try:
        run_agent()
    except KeyboardInterrupt:
        print("\n\nGoodbye!")
        sys.exit(0)
    except Exception as e:
        print(f"\n\nFatal error: {e}")
        sys.exit(1)


if __name__ == "__main__":
    main()
