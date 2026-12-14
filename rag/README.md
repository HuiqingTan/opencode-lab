# RAG demo

The smallest useful retrieval-augmented generation loop on top of OpenCode v2:
retrieve from local Markdown, hand the chunks to the model through the HTTP API,
print the answer.

```
question → kb/*.md (BM25, stdlib only) → prompt with context → opencode serve /api → answer
```

## Run

```bash
cd rag
python ask.py "reviewer 的 mode 为什么是 all"
python ask.py --k 5 "怎么确认插件生效"
```

Python 3.8+, and `opencode` on `PATH`. There is nothing to install: `retriever.py`
uses only `re`, `math` and `collections`.

## Files

| File | What it does |
| --- | --- |
| `retriever.py` | splits `kb/*.md` on `## `, tokenizes latin words + CJK character bigrams, ranks chunks with BM25 |
| `ask.py` | retrieves top-k, builds the prompt, starts `opencode serve`, asks, polls, prints |
| `kb/*.md` | the knowledge base: five notes about this repo's own extension points |

Retrieval can be debugged on its own, without any model call:

```bash
python retriever.py "commit-style 什么时候加载"
```

## From inside OpenCode

The same retriever is also an MCP tool, so you can ask without leaving the TUI:

```
/ask why is reviewer mode all
```

Three pieces, each with one job:

| Piece | File | Job |
| --- | --- | --- |
| Command | `.opencode/commands/ask.md` | entrance only — `agent: rag-answer`, body `$ARGUMENTS` |
| Agent | `.opencode/agents/rag-answer.md` | rules — call `rag_search` first, answer from snippets only, cite sources; `edit` and `shell` denied |
| MCP tool | `rag/rag_server.py` | the retrieval itself — `kb` path hard-coded, `query` treated as text, output truncated |

`opencode mcp list` should show `rag-kb connected`. The tool is `rag_search`,
returning `[source] score=...` blocks. The index is rebuilt whenever a kb file
changes, so editing the knowledge base needs no restart.

`/ask.cn` does the same through `rag-answer.cn`.

## What happens on each run

1. **Retrieve** — top-k chunks are printed with their BM25 score and source anchor (`file.md#heading`).
2. **Start server** — a throwaway `opencode serve` starts on a free port with a random password passed via `OPENCODE_SERVER_PASSWORD`. The API is HTTP basic auth, user `opencode`.
3. **Ask** — `POST /api/session` creates a session, `POST /api/session/:id/prompt` with `{"text": ...}` sends the prompt. The prompt tells the model to answer from the context only and not to call tools.
4. **Answer** — the script polls `GET /api/session/:id/message` until the assistant message has `time.completed`, prints the text, deletes the session and stops the server.

One run takes about 20 seconds on the free model configured in `opencode.json`.

## Tweak

- **Knowledge** — add more `.md` files to `kb/`. Every `## ` heading becomes one chunk, so keep sections short and self-contained.
- **Recall** — `--k` (default 3) and `--timeout` (default 180s).
- **Model** — the script does not pick one; it uses whatever the server defaults to. Change `agents.build.model` in `opencode.json`.
- **Binary** — set `OPENCODE_BIN` if `opencode` is not on `PATH`.

The demo deliberately owns its own server process: it starts one, uses it, and
kills it. If you already run `opencode serve`, do not point this script at it —
that would break the "delete the session when done" cleanup.
