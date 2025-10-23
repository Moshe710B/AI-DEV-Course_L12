# Gmail Assistant Agent - Architecture

## System Overview

The Gmail Assistant Agent is a conversational AI interface for querying Gmail inboxes using natural language. It follows a modular architecture with clear separation of concerns.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────┐
│                        User Interface                            │
│                    (Terminal/Console)                            │
└───────────────────────────┬─────────────────────────────────────┘
                            │
                            │ Natural Language Query
                            │
                            ▼
┌─────────────────────────────────────────────────────────────────┐
│                      Gmail Agent                                 │
│                      (agent.py)                                  │
│                                                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │ Conversation │  │    Query     │  │   Display    │          │
│  │   Handler    │─▶│   Parser     │◀─│   Module     │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
│         │                  │                  ▲                  │
│         │                  │                  │                  │
│         │                  ▼                  │                  │
│         │          ┌──────────────┐           │                  │
│         └─────────▶│  MCP Client  │───────────┘                  │
│                    └──────────────┘                              │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          │ HTTP/JSON Request
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                    MCP Server                                    │
│                  (localhost:8000)                                │
│                                                                   │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐          │
│  │   OAuth2     │  │    Gmail     │  │  Credential  │          │
│  │   Handler    │─▶│   Service    │◀─│   Manager    │          │
│  └──────────────┘  └──────────────┘  └──────────────┘          │
└─────────────────────────┬───────────────────────────────────────┘
                          │
                          │ Authenticated API Calls
                          │
                          ▼
┌─────────────────────────────────────────────────────────────────┐
│                     Gmail API                                    │
│                 (Google Cloud)                                   │
└─────────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Main Entry Point (`main.py`)

**Responsibilities:**
- Application bootstrapping
- Error handling at top level
- Graceful shutdown

**Key Functions:**
- `main()`: Entry point that initializes and runs the agent

---

### 2. Agent Module (`app/agent.py`)

**Responsibilities:**
- Orchestrate entire user flow
- Manage conversational state
- Coordinate between modules
- Handle user commands

**Key Classes:**
- `GmailAgent`: Main agent class

**Key Methods:**
- `start()`: Initialize agent and check prerequisites
- `_interactive_loop()`: Main conversation loop
- `_process_query()`: Process user query end-to-end
- `_check_server_health()`: Verify MCP server availability

**Flow:**
```
User Input → Parse Command → Check Health → Parse Query → Fetch Data → Display Results
```

---

### 3. Configuration Module (`app/config.py`)

**Responsibilities:**
- Centralized configuration management
- Environment variable loading
- Default value definitions
- Configuration validation

**Key Variables:**
- `MCP_SERVER_URL`: MCP server endpoint
- `MCP_TIMEOUT`: Request timeout
- `DEFAULT_MAX_RESULTS`: Default result limit
- `MAX_RESULTS_DISPLAY`: Display limit

**Configuration Sources:**
1. `.env` file (development)
2. Environment variables (production)
3. Default values (fallback)

---

### 4. MCP Client Module (`app/mcp_client.py`)

**Responsibilities:**
- HTTP communication with MCP server
- Request/response handling
- Retry logic with exponential backoff
- Error classification

**Key Classes:**
- `MCPClient`: HTTP client for MCP server
- `MCPClientError`: Base exception class
- `MCPServerUnavailableError`: Connection errors
- `MCPAuthenticationError`: Auth failures

**Key Methods:**
- `check_health()`: Ping MCP server
- `check_auth_status()`: Verify authentication
- `fetch_emails()`: Fetch emails with filters

**Error Handling:**
```
Request → Try 1 → Fail → Wait 1s → Try 2 → Fail → Wait 2s → Try 3 → Raise Error
```

---

### 5. Query Parser Module (`app/query_parser.py`)

**Responsibilities:**
- Natural language understanding
- Parameter extraction (sender, keywords, dates)
- Date parsing (relative and absolute)
- Query validation

**Key Classes:**
- `QueryParser`: Main parser class
- `QueryParseError`: Parse error exception

**Key Methods:**
- `parse()`: Main parsing entry point
- `_extract_sender()`: Extract email/name from query
- `_extract_keywords()`: Extract search keywords
- `_extract_date_range()`: Parse date expressions

**Parsing Strategy:**
```
Input Query
    ↓
Extract Sender (regex patterns)
    ↓
Extract Keywords (content indicators)
    ↓
Extract Date Range (relative/absolute)
    ↓
Apply Defaults
    ↓
Return Structured Params
```

**Supported Patterns:**
- **Sender**: Email addresses, names after "from"
- **Keywords**: After "about", "containing", "regarding"
- **Dates**: Relative (yesterday, last week) and absolute (2024-01-15)

---

### 6. Display Module (`app/display.py`)

**Responsibilities:**
- Format and display email results
- Rich terminal formatting
- Error/info messages
- Help and greeting displays

**Key Classes:**
- `EmailDisplay`: Display handler using Rich library

**Key Methods:**
- `display_emails()`: Show email results in table
- `display_error()`: Show error messages
- `display_greeting()`: Welcome message
- `display_help()`: Show help information
- `display_searching()`: Loading indicator

**Display Features:**
- Color-coded tables
- Truncated snippets
- Formatted dates
- Result pagination
- Empty state handling

---

## Data Flow

### Typical Query Flow

1. **User Input**
   ```
   User: "Show me emails from john@example.com from last week"
   ```

2. **Query Parsing**
   ```python
   {
       "sender": "john@example.com",
       "date_range": {
           "start": "2024-01-14",
           "end": "2024-01-21"
       }
   }
   ```

3. **MCP Request**
   ```
   POST http://localhost:8000/fetch-emails
   Content-Type: application/json

   {
       "sender": "john@example.com",
       "date_range": {"start": "2024-01-14", "end": "2024-01-21"},
       "max_results": 50
   }
   ```

4. **MCP Response**
   ```json
   {
       "emails": [
           {
               "id": "msg_123",
               "date": "2024-01-20T14:30:00Z",
               "from": "john@example.com",
               "from_name": "John Doe",
               "subject": "Meeting Tomorrow",
               "snippet": "Hi, don't forget..."
           }
       ],
       "total_count": 5,
       "returned_count": 5
   }
   ```

5. **Display Output**
   ```
   Found 5 email(s) matching your criteria

   ┌────────────┬──────────────┬────────────┬─────────────┐
   │ Date       │ From         │ Subject    │ Snippet     │
   ├────────────┼──────────────┼────────────┼─────────────┤
   │ 2024-01-20 │ John Doe     │ Meeting... │ Hi, don't...│
   └────────────┴──────────────┴────────────┴─────────────┘
   ```

---

## Error Handling Strategy

### Error Hierarchy

```
Exception
    └── MCPClientError (base)
        ├── MCPServerUnavailableError (connection issues)
        └── MCPAuthenticationError (auth failures)

    └── QueryParseError (parsing failures)
```

### Error Handling Levels

1. **Network Errors**: Retry with exponential backoff
2. **Auth Errors**: Don't retry, inform user
3. **Parse Errors**: Show examples, don't retry
4. **Client Errors**: Show user-friendly message

### User-Facing Error Messages

- **MCP Server Down**: "Cannot connect to MCP server. Please ensure it's running..."
- **Not Authenticated**: "Gmail authentication required. Visit /auth/start..."
- **Parse Error**: "I didn't understand that query. Try: 'emails from...'"
- **No Results**: "No emails found. Try broadening your search..."

---

## Security Considerations

### Credential Isolation
- **Agent never sees OAuth tokens**
- All credentials handled by MCP server
- Agent only sends search parameters

### Input Validation
- All user inputs sanitized before MCP request
- Regex patterns prevent injection
- Email validation

### Network Security
- Communication only with localhost
- No external network calls from agent
- HTTPS ready for future remote MCP

---

## Dependencies

### Core Libraries

| Library | Purpose | Version |
|---------|---------|---------|
| `requests` | HTTP client | 2.31.0+ |
| `rich` | Terminal formatting | 13.7.0+ |
| `python-dateutil` | Date parsing | 2.8.2+ |
| `python-dotenv` | Environment config | 1.0.0+ |

### Development Libraries

| Library | Purpose | Version |
|---------|---------|---------|
| `pytest` | Testing framework | 7.4.0+ |
| `pytest-mock` | Mocking support | 3.12.0+ |

---

## Testing Strategy

### Unit Tests
- **Query Parser**: Test all pattern variations
- **MCP Client**: Mock HTTP responses
- **Display**: Test formatting functions

### Integration Tests
- **End-to-End**: Mock MCP server, full flow
- **Error Scenarios**: Connection failures, auth errors

### Test Coverage
- Target: >70% coverage
- Focus: Core parsing and client logic
- Tools: pytest, pytest-mock

---

## Performance Characteristics

### Response Times
- Query parsing: <10ms
- MCP request: 1-5 seconds (depends on Gmail API)
- Display rendering: <100ms

### Resource Usage
- Memory: ~50MB typical
- CPU: Minimal (I/O bound)
- Network: Localhost only

### Scalability
- Single-user design
- Handles 100+ email results
- Pagination for large datasets

---

## Future Enhancements

### Phase 2
- [ ] Advanced NLP with Google Gemini
- [ ] Email actions (read, archive, label)
- [ ] Multi-account support
- [ ] Export to CSV

### Phase 3
- [ ] Voice interface
- [ ] Email composition
- [ ] Analytics dashboard
- [ ] Calendar integration

---

## Troubleshooting

### Common Issues

1. **Import Errors**
   - Solution: Activate virtual environment
   - Check: `pip list` shows all dependencies

2. **MCP Connection Failed**
   - Solution: Start MCP server first
   - Check: `curl http://localhost:8000/health`

3. **Parse Errors**
   - Solution: Rephrase query with clearer keywords
   - Check: Use examples from help

---

## Development Guidelines

### Code Style
- Follow PEP 8
- Type hints for public methods
- Docstrings for all classes/functions

### Module Organization
```
app/
├── __init__.py      # Package initialization
├── agent.py         # Main orchestration
├── config.py        # Configuration
├── mcp_client.py    # HTTP client
├── query_parser.py  # NLP parsing
└── display.py       # UI formatting
```

### Adding New Features

1. Update relevant module
2. Add tests
3. Update documentation
4. Test end-to-end flow

---

## Conclusion

The Gmail Assistant Agent is designed with:
- **Modularity**: Clear separation of concerns
- **Extensibility**: Easy to add new features
- **Reliability**: Robust error handling
- **Security**: Credential isolation
- **Usability**: Friendly user interface

Each module can be developed, tested, and maintained independently while working together to provide a seamless user experience.
