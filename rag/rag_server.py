#!/usr/bin/env python3
"""RAG knowledge-base MCP server (stdio, newline-delimited JSON-RPC).

把 rag/ 目录变成一个 MCP 工具：模型调用 `rag_search`，服务器用本地 BM25 检索
`rag/kb/*.md`，返回命中的小节。只用标准库。

Exposes one tool / 只暴露一个工具:
  rag_search - BM25 over rag/kb/*.md, returns the top sections with source anchors

Safety / 安全边界
  - the knowledge directory is fixed at import time, it is not a tool argument
    知识目录在代码里写死，不是工具参数
  - `query` is only ever used as text, never as a path
    query 只当文本用，绝不拼路径
  - the response is truncated, so one call cannot flood the context
    返回内容会截断，避免一次塞爆上下文
"""

import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
if HERE not in sys.path:
    sys.path.insert(0, HERE)

from retriever import Retriever  # noqa: E402  (same directory, imported after sys.path fix)

SERVER_NAME = "rag-kb"
SERVER_VERSION = "0.1.0"
DEFAULT_PROTOCOL = "2024-11-05"

KB_DIR = os.path.join(HERE, "kb")
DEFAULT_K = 3
MAX_K = 3
MAX_CHARS = 4000

TOOLS = [
    {
        "name": "rag_search",
        "description": (
            "Search this repository's local knowledge base (rag/kb) about OpenCode v2 "
            "agents, commands, skills, MCP servers and runtime plugins. Call this before "
            "answering any factual question about how this repository works."
        ),
        "inputSchema": {
            "type": "object",
            "properties": {
                "query": {
                    "type": "string",
                    "description": "Keywords or a natural-language question, Chinese or English",
                },
                "k": {
                    "type": "integer",
                    "description": "How many sections to return, 1-3 (default 3). Keep it at 3 unless the question spans several topics.",
                },
            },
            "required": ["query"],
            "additionalProperties": False,
        },
    }
]

_retriever = None
_stamp = None


def kb_stamp():
    """Cheap fingerprint of kb/, so edits take effect without a restart."""
    try:
        return tuple(
            (name, os.stat(os.path.join(KB_DIR, name)).st_mtime)
            for name in sorted(os.listdir(KB_DIR))
            if name.endswith(".md")
        )
    except OSError:
        return None


def get_retriever():
    """Build the index on first use, and rebuild it when kb/ changes.

    首次调用时才建索引；知识库文件一变就重建，改内容不用重启 server。
    """
    global _retriever, _stamp
    stamp = kb_stamp()
    if _retriever is None or stamp != _stamp:
        _retriever = Retriever(KB_DIR)
        _stamp = stamp
    return _retriever


def send(message):
    sys.stdout.write(json.dumps(message, ensure_ascii=False) + "\n")
    sys.stdout.flush()


def text_result(text, is_error=False):
    return {"content": [{"type": "text", "text": text}], "isError": is_error}


def search(query, k):
    hits = get_retriever().search(query, k=k)
    if not hits:
        return text_result("No matching section in the knowledge base.")
    blocks = []
    for score, (source, text) in hits:
        blocks.append("[%s] score=%.2f\n%s" % (source, score, text))
    output = "\n\n".join(blocks)
    if len(output) > MAX_CHARS:
        output = output[:MAX_CHARS] + "\n[truncated]"
    return text_result(output)


def call_tool(name, arguments):
    if name != "rag_search":
        return text_result("Unknown tool: %s" % name, True)

    query = arguments.get("query")
    if not isinstance(query, str) or not query.strip():
        return text_result("Argument 'query' must be a non-empty string.", True)

    try:
        k = int(arguments.get("k") or DEFAULT_K)
    except (TypeError, ValueError):
        k = DEFAULT_K
    k = max(1, min(k, MAX_K))

    try:
        return search(query, k)
    except Exception as exc:  # a broken knowledge base must not kill the server
        return text_result("Knowledge base unavailable: %s" % exc, True)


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
        send(
            {
                "jsonrpc": "2.0",
                "id": request_id,
                "error": {"code": -32601, "message": "Method not found: %s" % method},
            }
        )
        return

    send({"jsonrpc": "2.0", "id": request_id, "result": result})


def main():
    # MCP is UTF-8 end to end; Windows otherwise falls back to the ANSI code page.
    # MCP 全程 UTF-8，Windows 默认代码页会把中文 query 弄乱。
    for stream in (sys.stdin, sys.stdout):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")

    for line in sys.stdin:
        line = line.strip()
        if not line:
            continue
        try:
            handle(json.loads(line))
        except Exception as exc:  # keep the server alive on bad input
            send(
                {
                    "jsonrpc": "2.0",
                    "id": None,
                    "error": {"code": -32603, "message": "Internal error: %s" % exc},
                }
            )


if __name__ == "__main__":
    main()
