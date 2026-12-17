# ContextVault — MCP Memory Workbench

A local-first knowledge server that exposes persistent notes to compatible AI clients through the Model Context Protocol (MCP).

## What makes it interesting
- Implements MCP tools and a resource, not just a chat UI.
- SQLite persistence with full-text search (FTS5).
- Add/search/get/list/delete tools with explicit delete confirmation.
- Runs locally over stdio; no cloud database or model API key required.

## Setup
Python 3.10+:
```bash
cd next-gen-ai/mcp-memory-workbench
python -m venv .venv
# activate, then:
pip install -r requirements.txt
python server.py
```
The server uses stdio, so launch it from an MCP-compatible desktop client. Example configuration (adjust absolute paths):
```json
{
  "mcpServers": {
    "contextvault": {
      "command": "python",
      "args": ["/absolute/path/to/server.py"]
    }
  }
}
```

## MCP tools
- add_note(title, body, tags)
- search_notes(query, limit)
- get_note(note_id)
- list_notes(limit)
- delete_note(note_id, confirm) — requires explicit confirmation.

## Safety and scope
The vault stores data locally in SQLite. Treat connected MCP clients as trusted software: a client with tool access can read saved notes. Do not store passwords, access tokens, financial credentials or other secrets. This project provides memory tools; the connected host supplies the LLM/agent experience.
