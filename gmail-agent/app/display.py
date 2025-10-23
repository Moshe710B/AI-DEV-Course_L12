"""Data display and formatting for email results."""

from typing import List, Dict, Any
from datetime import datetime
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text

from app.config import MAX_RESULTS_DISPLAY, SNIPPET_MAX_LENGTH


class EmailDisplay:
    """Display email data in formatted tables."""

    def __init__(self):
        """Initialize the display handler."""
        self.console = Console()

    def display_emails(self, data: Dict[str, Any]) -> None:
        """Display email results in a formatted table.

        Args:
            data: Dictionary containing 'emails', 'total_count', 'returned_count'
        """
        emails = data.get('emails', [])
        total_count = data.get('total_count', len(emails))
        returned_count = data.get('returned_count', len(emails))

        if not emails:
            self._display_no_results()
            return

        # Display result summary
        summary = f"Found [bold green]{total_count}[/bold green] email(s) matching your criteria"
        if returned_count < total_count:
            summary += f" (showing first {returned_count})"

        self.console.print(f"\n{summary}\n")

        # Create table
        table = Table(show_header=True, header_style="bold cyan")
        table.add_column("Date", style="dim", width=20)
        table.add_column("From", width=30)
        table.add_column("Subject", width=35)
        table.add_column("Snippet", width=50)

        # Limit displayed results
        display_limit = min(len(emails), MAX_RESULTS_DISPLAY)
        for i, email in enumerate(emails[:display_limit]):
            date_str = self._format_date(email.get('date', ''))
            from_str = self._format_sender(email.get('from', ''), email.get('from_name', ''))
            subject_str = self._truncate(email.get('subject', '(No subject)'), 35)
            snippet_str = self._truncate(email.get('snippet', ''), SNIPPET_MAX_LENGTH)

            table.add_row(date_str, from_str, subject_str, snippet_str)

        self.console.print(table)

        # Show message if more results available
        if len(emails) > MAX_RESULTS_DISPLAY:
            remaining = len(emails) - MAX_RESULTS_DISPLAY
            self.console.print(
                f"\n[dim]... and {remaining} more email(s) (results truncated)[/dim]"
            )

    def _display_no_results(self) -> None:
        """Display message when no emails match the criteria."""
        panel = Panel(
            "[yellow]No emails found matching your criteria.[/yellow]\n\n"
            "Try:\n"
            "  • Broadening your date range\n"
            "  • Using different keywords\n"
            "  • Checking the sender email address\n"
            "  • Removing some filters",
            title="No Results",
            border_style="yellow"
        )
        self.console.print(panel)

    def _format_date(self, date_str: str) -> str:
        """Format date string for display.

        Args:
            date_str: ISO 8601 date string

        Returns:
            Formatted date string
        """
        if not date_str:
            return "Unknown date"

        try:
            dt = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
            return dt.strftime('%Y-%m-%d %H:%M')
        except (ValueError, AttributeError):
            return date_str[:16] if len(date_str) > 16 else date_str

    def _format_sender(self, email: str, name: str = None) -> str:
        """Format sender information for display.

        Args:
            email: Sender email address
            name: Sender display name

        Returns:
            Formatted sender string
        """
        if name and name != email:
            return f"{name} <{email}>"[:30]
        return email[:30]

    def _truncate(self, text: str, max_length: int) -> str:
        """Truncate text to maximum length.

        Args:
            text: Text to truncate
            max_length: Maximum length

        Returns:
            Truncated text with ellipsis if needed
        """
        if not text:
            return ""

        text = text.strip()
        if len(text) <= max_length:
            return text

        return text[:max_length - 3] + "..."

    def display_error(self, error_message: str, title: str = "Error") -> None:
        """Display error message in a formatted panel.

        Args:
            error_message: Error message to display
            title: Title for the error panel
        """
        panel = Panel(
            f"[red]{error_message}[/red]",
            title=title,
            border_style="red"
        )
        self.console.print(panel)

    def display_info(self, message: str, title: str = "Info") -> None:
        """Display info message in a formatted panel.

        Args:
            message: Info message to display
            title: Title for the info panel
        """
        panel = Panel(
            f"[cyan]{message}[/cyan]",
            title=title,
            border_style="cyan"
        )
        self.console.print(panel)

    def display_success(self, message: str, title: str = "Success") -> None:
        """Display success message in a formatted panel.

        Args:
            message: Success message to display
            title: Title for the success panel
        """
        panel = Panel(
            f"[green]{message}[/green]",
            title=title,
            border_style="green"
        )
        self.console.print(panel)

    def display_greeting(self) -> None:
        """Display welcome greeting and agent introduction."""
        greeting = Text()
        greeting.append("\n")
        greeting.append("  Gmail Assistant Agent", style="bold cyan")
        greeting.append("\n\n")
        greeting.append("  I can help you search your Gmail inbox using natural language!\n\n", style="dim")
        greeting.append("  Examples:\n", style="bold")
        greeting.append("    • Show me emails from john@example.com from last week\n", style="dim")
        greeting.append("    • Find emails containing 'invoice' from the past 30 days\n", style="dim")
        greeting.append("    • Get emails from sarah about project status\n", style="dim")
        greeting.append("    • Show me emails from yesterday\n\n", style="dim")
        greeting.append("  Type 'help' for more examples or 'quit' to exit.\n", style="dim")

        panel = Panel(
            greeting,
            border_style="cyan",
            padding=(1, 2)
        )
        self.console.print(panel)

    def display_help(self) -> None:
        """Display help information."""
        help_text = Text()
        help_text.append("\n")
        help_text.append("Available Commands:\n", style="bold cyan")
        help_text.append("  help  - Show this help message\n", style="dim")
        help_text.append("  quit  - Exit the agent\n", style="dim")
        help_text.append("  exit  - Exit the agent\n\n", style="dim")

        help_text.append("Query Patterns:\n", style="bold cyan")
        help_text.append("  • By sender: 'emails from john@example.com'\n", style="dim")
        help_text.append("  • By keyword: 'emails about meeting'\n", style="dim")
        help_text.append("  • By date: 'emails from last week'\n", style="dim")
        help_text.append("  • Combined: 'emails from boss@company.com about project from last month'\n\n", style="dim")

        help_text.append("Date Formats:\n", style="bold cyan")
        help_text.append("  • Relative: yesterday, today, last week, past 30 days\n", style="dim")
        help_text.append("  • Absolute: 2024-01-15, Jan 15, January 15 2024\n", style="dim")
        help_text.append("  • Range: between Jan 1 and Jan 31\n", style="dim")

        panel = Panel(
            help_text,
            title="Help",
            border_style="cyan",
            padding=(1, 2)
        )
        self.console.print(panel)

    def display_searching(self) -> None:
        """Display searching message."""
        self.console.print("\n[cyan]Searching your inbox...[/cyan]")


# Convenience function
def get_display() -> EmailDisplay:
    """Get an instance of the email display."""
    return EmailDisplay()
