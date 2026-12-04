#!/usr/bin/env python3
"""Minimal MCP server (stdio, newline-delimited JSON-RPC), Python stdlib only.

Tools:
  py_text_stats  - lines / words / characters of a text
  py_now         - current local time, proves the code really runs on this machine
"""

import json
import sys
from datetime import datetime

SERVER_NAME = "python-lab"
SERVER_VERSION = "0.1.0"
DEFAULT_PROTOCOL = "2024-11-05"

TOOLS = [
    {
        "name": "py_text_stats",
        "description": "Count lines, words and characters of a text using local Python.",
        "inputSchema": {
            "type": "object",
            "properties": {"text": {"type": "string", "description": "Text to analyse"}},
            "required": ["text"],
            "additionalProperties": False,
        },
    },
    {
        "name": "py_now",
        "description": "Return the current local date and time from the Python process.",
        "inputSchema": {"type": "object", "properties": {}, "additionalProperties": False},
    },
]


def send(message):
    sys.stdout.write(json.dumps(message, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def text_result(text, is_error=False):
    return {"content": [{"type": "text", "text": text}], "isError": is_error}


def call_tool(name, arguments):
    if name == "py_text_stats":
        text = arguments.get("text")
        if not isinstance(text, str):
            return text_result("Argument 'text' must be a string.", True)
        lines = len(text.splitlines())
        words = len(text.split())
        chars = len(text)
        return text_result(f"lines={lines} words={words} chars={chars} (python {sys.version.split()[0]})")

    if name == "py_now":
        return text_result(datetime.now().astimezone().isoformat(timespec="seconds"))

    return text_result(f"Unknown tool: {name}", True)


def handle(request):
    method = request.get("method")
    request_id = request.get("id")
    params = request.get("params") or {}

    if request_id is None:  # notification, e.g. notifications/initialized
        return

    if method == "initialize":
        result = {
            "protocolVersion": params.get("protocolVersion") or DEFAULT_PROTOCOL,
            "capabilities": {"tools": {"listChanged": False}},
            "serverInfo": {"name": SERVER_NAME, "version": SERVER_VERSION},
        }
    elif method == "ping":
        result = {}
    elif method == "tools/list":
        result = {"tools": TOOLS}
    elif method == "tools/call":
        result = call_tool(params.get("name"), params.get("arguments") or {})
    else:
        send({"jsonrpc": "2.0", "id": request_id,
              "error": {"code": -32601, "message": f"Method not found: {method}"}})
        return

    send({"jsonrpc": "2.0", "id": request_id, "result": result})


def main():
    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            handle(json.loads(line))
        except Exception as exc:  # keep the server alive on bad input
            send({"jsonrpc": "2.0", "id": None,
                  "error": {"code": -32603, "message": f"Internal error: {exc}"}})


if __name__ == "__main__":
    main()
