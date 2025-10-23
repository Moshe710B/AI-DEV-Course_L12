# Gmail Assistant Agent

An intelligent conversational AI agent for querying your Gmail inbox using natural language. The agent provides an intuitive interface to search emails without needing to understand API syntax or Gmail's advanced search operators.

## Overview

The Gmail Assistant Agent is part of a two-component architecture:
- **MCP Server**: Handles Gmail API authentication and data fetching
- **Gmail Agent** (this component): Provides conversational interface for users

This agent communicates with a local MCP (My Control Plane) server to retrieve email data securely, ensuring that OAuth credentials are never handled directly by the agent.

## Architecture

```
User Input → Gmail Agent → Query Parser → MCP Client → MCP Server (localhost:8000)
                ↓                                              ↓
           Display Module ← ← ← ← ← ← ← ← ← ← ← ← ← ← JSON Response
                ↓
           Formatted Table Output
```

## Features

- **Natural Language Queries**: Search emails using conversational language
- **Smart Query Parsing**: Automatically extracts sender, keywords, and date ranges
- **Rich Display**: Beautiful table formatting with color-coded results
- **Error Handling**: User-friendly error messages with helpful suggestions
- **Flexible Date Parsing**: Supports both relative ("last week") and absolute dates
- **Interactive Session**: Continuous conversation with context retention
- **Secure**: Never handles OAuth credentials directly

## Requirements

- Python 3.8 or higher
- Running MCP server (on `localhost:8000`)
- Active Gmail API authentication via MCP server

## Installation

### 1. Clone or Download the Project

```bash
cd gmail-agent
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

### 4. Configure Environment Variables

Create a `.env` file in the project root:

```bash
cp .env.example .env
```

Edit `.env` with your configuration:

```bash
# MCP Server Configuration
MCP_SERVER_URL=http://localhost:8000
MCP_TIMEOUT=30

# Google Generative AI API Key (optional for advanced NLP)
GOOGLE_API_KEY=your_api_key_here

# Logging
LOG_LEVEL=INFO
LOG_FILE=./logs/agent.log
```

**Note**: The `GOOGLE_API_KEY` is optional and only needed for advanced natural language processing features. Basic query parsing works without it.

## Usage

### Starting the Agent

```bash
python main.py
```

### Example Queries

The agent understands various natural language patterns:

#### By Sender
```
Show me emails from john@example.com
Get emails from sarah
Emails sent by boss@company.com
```

#### By Keywords
```
Find emails about meeting
Show emails containing invoice
Emails regarding project status
```

#### By Date
```
Emails from yesterday
Show me emails from last week
Get emails from the past 30 days
Emails from last month
Between Jan 1 and Jan 31
```

#### Combined Queries
```
Show me emails from john@example.com about project from last week
Find emails from boss@company.com containing report from yesterday
Get emails about meeting from the past 7 days
```

### Special Commands

- `help` - Display help information with examples
- `quit` or `exit` - Exit the agent
- Press `Ctrl+C` - Interrupt current operation

## Query Patterns

### Sender Extraction
The parser recognizes:
- Email addresses: `john@example.com`
- Names after "from": `from John`, `from Sarah`
- Phrases: `sent by`, `emails by`

### Keyword Extraction
Looks for content indicators:
- `about [keyword]`
- `containing [keyword]`
- `regarding [keyword]`
- `with [keyword]`
- Quoted keywords: `"project update"`

### Date Range Parsing

**Relative Dates**:
- `yesterday`, `today`
- `last week`, `past week`
- `last 7 days`, `past 30 days`
- `last month`, `past month`

**Absolute Dates**:
- ISO format: `2024-01-15`
- Month/Day: `Jan 15`, `January 15`
- Full: `January 15, 2024`

**Date Ranges**:
- `between Jan 1 and Jan 31`
- `from 2024-01-01 to 2024-01-31`

**Default**: If no date range is specified, searches last 7 days.

## Configuration

### Environment Variables

| Variable | Description | Default |
|----------|-------------|---------|
| `MCP_SERVER_URL` | MCP server base URL | `http://localhost:8000` |
| `MCP_TIMEOUT` | Request timeout (seconds) | `30` |
| `GOOGLE_API_KEY` | Google Generative AI API key | (empty) |
| `LOG_LEVEL` | Logging level | `INFO` |
| `LOG_FILE` | Log file path | `./logs/agent.log` |

### Display Configuration

Edit [app/config.py](app/config.py) to customize:
- `MAX_RESULTS_DISPLAY`: Maximum emails shown in table (default: 25)
- `SNIPPET_MAX_LENGTH`: Maximum snippet length (default: 100)
- `DEFAULT_MAX_RESULTS`: Maximum results fetched from API (default: 50)
- `DEFAULT_DATE_RANGE_DAYS`: Default date range if not specified (default: 7)

## Troubleshooting

### "Cannot connect to MCP server"

**Problem**: Agent cannot reach the MCP server.

**Solution**:
1. Verify MCP server is running:
   ```bash
   curl http://localhost:8000/health
   ```
2. Check MCP server is on correct port (8000)
3. Ensure no firewall blocking localhost connections
4. Verify `MCP_SERVER_URL` in `.env` is correct

### "Gmail authentication required"

**Problem**: MCP server hasn't authenticated with Gmail.

**Solution**:
1. Navigate to MCP server directory
2. Start MCP server if not running
3. Visit `http://localhost:8000/auth/start`
4. Complete OAuth flow to grant Gmail access
5. Restart the Gmail Agent

### "Query parse error"

**Problem**: Agent couldn't understand the query.

**Solution**:
- Rephrase using clearer keywords (`from`, `about`, `containing`)
- Use quotes for multi-word keywords: `about "project update"`
- Specify date more explicitly: `from last 7 days` instead of `recently`
- Type `help` to see example queries

### No Results Found

**Problem**: Query returns no emails.

**Suggestions**:
- Broaden date range: try `last 30 days` instead of `last week`
- Remove some filters (try just sender or just keywords)
- Check spelling of email addresses
- Verify emails exist in your Gmail inbox

## Project Structure

```
gmail-agent/
├── main.py                 # Main entry point
├── requirements.txt        # Python dependencies
├── .env.example           # Environment template
├── .gitignore            # Git ignore rules
├── README.md             # This file
├── app/
│   ├── __init__.py
│   ├── agent.py          # Main agent logic and conversation flow
│   ├── config.py         # Configuration management
│   ├── mcp_client.py     # MCP server HTTP client
│   ├── query_parser.py   # Natural language query parser
│   └── display.py        # Rich table display and formatting
├── tests/                # Unit and integration tests
└── logs/                 # Log files (auto-created)
```

## Development

### Running Tests

```bash
pytest tests/ -v
```

### Adding New Query Patterns

To add new query patterns, edit [app/query_parser.py](app/query_parser.py):

1. Add new regex patterns to `RELATIVE_DATE_PATTERNS` for dates
2. Extend `_extract_keywords()` for new keyword indicators
3. Add patterns to `_extract_sender()` for sender extraction

### Logging

Logs are written to `./logs/agent.log` by default. To view logs:

```bash
tail -f logs/agent.log
```

## API Integration

### MCP Server Endpoints Used

- `GET /health` - Health check
- `GET /auth/status` - Check authentication status
- `POST /fetch-emails` - Fetch emails with filters

### Request Format

```json
{
  "sender": "user@example.com",
  "keywords": "report",
  "date_range": {
    "start": "2024-01-01",
    "end": "2024-01-31"
  },
  "max_results": 50
}
```

### Response Format

```json
{
  "emails": [
    {
      "id": "msg_12345",
      "date": "2024-01-15T09:30:00Z",
      "from": "sender@example.com",
      "from_name": "John Doe",
      "subject": "Monthly Report",
      "snippet": "Here is the monthly report..."
    }
  ],
  "total_count": 25,
  "returned_count": 25
}
```

## Security

- **No Credential Handling**: Agent never accesses OAuth tokens
- **Local Only**: Communicates only with localhost MCP server
- **Input Validation**: All user inputs are sanitized before sending to MCP
- **Error Safety**: Error messages never expose sensitive data

## Future Enhancements

### Phase 2
- Email actions (mark as read, archive, label)
- Advanced filters (attachments, importance, labels)
- Multi-account support
- Voice interface
- Export results to CSV

### Phase 3
- Email composition and replies
- Analytics and insights
- Calendar and task integration
- Smart query suggestions

## Contributing

This is an educational project. Contributions should:
- Follow existing code style
- Include tests for new features
- Update documentation
- Handle errors gracefully

## License

Educational project - see course materials for licensing.

## Support

For issues:
1. Check troubleshooting section above
2. Review MCP server logs
3. Verify `.env` configuration
4. Check MCP server is authenticated with Gmail

## Acknowledgments

Built using:
- Google Agent Development Kit (ADK)
- Rich library for terminal formatting
- python-dateutil for date parsing
- Requests for HTTP communication

---

**Note**: This agent requires a running MCP server. Refer to the MCP Server documentation for setup instructions.
