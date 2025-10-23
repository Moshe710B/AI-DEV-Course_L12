"""Gmail Assistant Agent - Main agent logic."""

import sys
from typing import Optional

from app.mcp_client import (
    MCPClient,
    MCPClientError,
    MCPServerUnavailableError,
    MCPAuthenticationError,
    get_mcp_client
)
from app.query_parser import QueryParser, QueryParseError, parse_query
from app.display import EmailDisplay, get_display
from app.config import validate_config, DEFAULT_MAX_RESULTS


class GmailAgent:
    """Gmail Assistant Agent for querying Gmail via natural language."""

    def __init__(self):
        """Initialize the Gmail Agent."""
        self.mcp_client = get_mcp_client()
        self.query_parser = QueryParser()
        self.display = get_display()
        self.running = False

    def start(self) -> None:
        """Start the agent and begin interactive session."""
        # Validate configuration
        try:
            validate_config()
        except ValueError as e:
            self.display.display_error(
                f"Configuration error: {str(e)}\n\n"
                "Please check your .env file or environment variables.",
                title="Configuration Error"
            )
            return

        # Check MCP server health
        if not self._check_server_health():
            return

        # Display greeting
        self.display.display_greeting()

        # Start interactive loop
        self.running = True
        self._interactive_loop()

    def _check_server_health(self) -> bool:
        """Check if MCP server is running and accessible.

        Returns:
            True if server is healthy, False otherwise
        """
        try:
            if not self.mcp_client.check_health():
                self.display.display_error(
                    "Cannot connect to MCP server.\n\n"
                    "Please ensure the MCP server is running:\n"
                    "  1. Navigate to the MCP server directory\n"
                    "  2. Activate virtual environment\n"
                    "  3. Run: uvicorn main:app --host 127.0.0.1 --port 8000\n\n"
                    f"Expected server URL: {self.mcp_client.server_url}",
                    title="MCP Server Unavailable"
                )
                return False

            # Check authentication status
            auth_status = self.mcp_client.check_auth_status()
            if not auth_status.get('authenticated', False):
                self.display.display_error(
                    "Gmail authentication required.\n\n"
                    "Please authenticate with Gmail:\n"
                    f"  Visit: {self.mcp_client.server_url}/auth/start\n"
                    "  Follow the OAuth flow to grant access\n\n"
                    "Then restart the agent.",
                    title="Authentication Required"
                )
                return False

            # Display authenticated user
            email = auth_status.get('email', 'Unknown')
            self.display.display_success(
                f"Connected to Gmail account: {email}",
                title="Connected"
            )

            return True

        except MCPServerUnavailableError as e:
            self.display.display_error(
                str(e) + "\n\n"
                "Please ensure the MCP server is running on the configured URL.",
                title="MCP Server Unavailable"
            )
            return False
        except MCPClientError as e:
            self.display.display_error(
                f"Error connecting to MCP server: {str(e)}",
                title="Connection Error"
            )
            return False

    def _interactive_loop(self) -> None:
        """Run the interactive query loop."""
        while self.running:
            try:
                # Get user input
                query = input("\n\n[Query] > ").strip()

                if not query:
                    continue

                # Handle special commands
                if query.lower() in ['quit', 'exit', 'q']:
                    self.display.console.print("\n[cyan]Goodbye! Happy emailing![/cyan]\n")
                    self.running = False
                    break

                if query.lower() in ['help', 'h', '?']:
                    self.display.display_help()
                    continue

                # Process the query
                self._process_query(query)

            except KeyboardInterrupt:
                self.display.console.print("\n\n[yellow]Interrupted by user[/yellow]")
                confirm = input("Do you want to quit? (y/n): ").strip().lower()
                if confirm in ['y', 'yes']:
                    self.running = False
                    self.display.console.print("\n[cyan]Goodbye![/cyan]\n")
                    break
            except EOFError:
                self.display.console.print("\n\n[cyan]Goodbye![/cyan]\n")
                self.running = False
                break
            except Exception as e:
                self.display.display_error(
                    f"Unexpected error: {str(e)}\n\n"
                    "Please try again or type 'help' for assistance.",
                    title="Error"
                )

    def _process_query(self, query: str) -> None:
        """Process a user query and display results.

        Args:
            query: Natural language query string
        """
        try:
            # Parse the query
            try:
                params = self.query_parser.parse(query)
            except QueryParseError as e:
                self.display.display_error(
                    f"{str(e)}\n\n"
                    "Try rephrasing your query. Examples:\n"
                    "  • Show me emails from john@example.com\n"
                    "  • Find emails about meeting from last week\n"
                    "  • Get emails from yesterday",
                    title="Query Parse Error"
                )
                return

            # Display what we're searching for
            self._display_query_summary(params)
            self.display.display_searching()

            # Fetch emails from MCP server
            try:
                params['max_results'] = DEFAULT_MAX_RESULTS
                results = self.mcp_client.fetch_emails(**params)
            except MCPAuthenticationError as e:
                self.display.display_error(
                    f"{str(e)}\n\n"
                    "Please authenticate with Gmail:\n"
                    f"  Visit: {self.mcp_client.server_url}/auth/start",
                    title="Authentication Error"
                )
                return
            except MCPServerUnavailableError as e:
                self.display.display_error(
                    f"{str(e)}\n\n"
                    "Please ensure the MCP server is running.",
                    title="Server Unavailable"
                )
                return
            except MCPClientError as e:
                self.display.display_error(
                    f"Error fetching emails: {str(e)}\n\n"
                    "Please try again or refine your query.",
                    title="Fetch Error"
                )
                return

            # Display results
            self.display.display_emails(results)

        except Exception as e:
            self.display.display_error(
                f"Unexpected error processing query: {str(e)}",
                title="Error"
            )

    def _display_query_summary(self, params: dict) -> None:
        """Display a summary of the parsed query parameters.

        Args:
            params: Parsed query parameters
        """
        summary_parts = []

        if 'sender' in params:
            summary_parts.append(f"from [bold]{params['sender']}[/bold]")

        if 'keywords' in params:
            summary_parts.append(f"containing [bold]'{params['keywords']}'[/bold]")

        if 'date_range' in params:
            date_range = params['date_range']
            summary_parts.append(
                f"between [bold]{date_range['start']}[/bold] and [bold]{date_range['end']}[/bold]"
            )

        if summary_parts:
            summary = "Searching for emails " + ", ".join(summary_parts)
            self.display.console.print(f"\n[dim]{summary}[/dim]")


def run_agent() -> None:
    """Run the Gmail Assistant Agent."""
    agent = GmailAgent()
    agent.start()


if __name__ == "__main__":
    run_agent()
