"""Derselbe Aufruf über Streamable HTTP. Vorher in einem zweiten Terminal starten:

fastmcp run kapitel07_erster_server/server.py --transport http --port 8000
"""

import requests

antwort = requests.post(
    "http://127.0.0.1:8000/mcp",
    headers={
        "Accept": "application/json, text/event-stream",
        "MCP-Protocol-Version": "2026-07-28",
        "Mcp-Method": "tools/call",
        "Mcp-Name": "zustand",
    },
    json={
        "jsonrpc": "2.0",
        "id": 1,
        "method": "tools/call",
        "params": {
            "name": "zustand",
            "arguments": {"item": "Bad_Temperatur"},
            "_meta": {
                "io.modelcontextprotocol/protocolVersion": "2026-07-28",
                "io.modelcontextprotocol/clientCapabilities": {},
            },
        },
    },
    timeout=30,
)
print(antwort.status_code, antwort.headers["Content-Type"])
print(antwort.text)
