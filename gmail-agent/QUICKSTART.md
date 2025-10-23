# Quick Start Guide - Gmail Assistant Agent

Get started with the Gmail Assistant Agent in 5 minutes!

## Prerequisites

- Python 3.8+ installed
- MCP Server running on `localhost:8000`
- Gmail authenticated via MCP Server

## Setup Steps

### 1. Navigate to Project Directory

```bash
cd gmail-agent
```

### 2. Create and Activate Virtual Environment

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Dependencies

```bash
pip install -r requirements.txt
```

### 4. Create Environment File

```bash
# Copy the example file
cp .env.example .env

# Edit .env with your settings (optional - defaults work for most cases)
```

For basic usage, the default settings work fine:
- `MCP_SERVER_URL=http://localhost:8000`
- `MCP_TIMEOUT=30`

### 5. Start the Agent

```bash
python main.py
```

## First Query

Once the agent starts, try these queries:

```
Show me emails from yesterday
```

```
Find emails from john@example.com
```

```
Get emails about meeting from last week
```

## Common Commands

- `help` - Show help and examples
- `quit` or `exit` - Exit the agent
- `Ctrl+C` - Interrupt current operation

## Troubleshooting

### "Cannot connect to MCP server"

**Check if MCP server is running:**
```bash
curl http://localhost:8000/health
```

If not running, start the MCP server first.

### "Gmail authentication required"

Visit `http://localhost:8000/auth/start` and complete the OAuth flow.

## Example Session

```
$ python main.py

╭─────────────────────────────────────────────────────╮
│                                                     │
│   Gmail Assistant Agent                             │
│                                                     │
│   I can help you search your Gmail inbox using     │
│   natural language!                                 │
│                                                     │
│   Examples:                                         │
│     • Show me emails from john@example.com          │
│     • Find emails containing 'invoice'              │
│     • Get emails from sarah about project status    │
│     • Show me emails from yesterday                 │
│                                                     │
│   Type 'help' for more examples or 'quit' to exit. │
│                                                     │
╰─────────────────────────────────────────────────────╯

[Query] > Show me emails from yesterday

Searching for emails between 2024-01-20 and 2024-01-21

Searching your inbox...

Found 5 email(s) matching your criteria

┌────────────────────┬──────────────────────┬─────────────────────────┬──────────────────┐
│ Date               │ From                 │ Subject                 │ Snippet          │
├────────────────────┼──────────────────────┼─────────────────────────┼──────────────────┤
│ 2024-01-20 14:30   │ john@example.com     │ Meeting Tomorrow        │ Hi, don't forg...│
│ 2024-01-20 10:15   │ sarah@company.com    │ Project Update          │ Here's the lat...│
└────────────────────┴──────────────────────┴─────────────────────────┴──────────────────┘

[Query] > quit

Goodbye! Happy emailing!
```

## Next Steps

- Read the full [README.md](README.md) for detailed documentation
- Try different query patterns
- Explore advanced date filtering
- Combine multiple filters

## Need Help?

- Type `help` in the agent for examples
- Check [README.md](README.md) for troubleshooting
- Review query patterns in documentation

Happy searching!
