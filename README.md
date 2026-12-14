# opencode-lab

English | [简体中文](README.zh-CN.md)

A tiny repo you can open with [OpenCode](https://opencode.ai) v2 and run right away. Six minimal samples cover five extension points:

**Agents · Commands · Skills · MCP (remote + local Python) · native Runtime Plugins**

No `npm install`, no build step, and no need to read the OpenCode source first. Each sample is a few lines to a few dozen lines of configuration, and each one can be triggered and verified on its own.

## UI tour

The six panels below redraw the real OpenCode v2 interface with monospace characters, based on screenshots taken in this repository. Chinese descriptions are paraphrased into English so the borders stay aligned; `(zh)` marks an item that has a Chinese counterpart.

### /mcp

```text
┌────────────────────────────────────────────────────────────────┐
│ MCP servers                                                    │
├────────────────────────────────────────────────────────────────┤
│ Search MCP servers                                             │
│                                                                │
│ ▌ context7                                    Connected ✓      │
│   python-lab                                  Connected ✓      │
│ /mcp · context7 (remote) + python-lab (local)                  │
└────────────────────────────────────────────────────────────────┘
```

Both servers declared in `opencode.json` completed the handshake: `context7` is remote, `python-lab` is a local Python process.

### /plugins

```text
┌────────────────────────────────────────────────────────────────┐
│ Plugins                                                        │
├────────────────────────────────────────────────────────────────┤
│ Search                                                         │
│                                                                │
│ Server                                                         │
│ ▌ audit-log                                      local         │
│   lab.hello                                      local         │
│   protect-secrets                                local         │
│ /plugins · three local JS files under .opencode/plugins/       │
└────────────────────────────────────────────────────────────────┘
```

Three local JS files under `.opencode/plugins/`; `local` means loaded from the repo rather than installed from npm.

### /agents

```text
┌────────────────────────────────────────────────────────────────┐
│ Agents                                                         │
├────────────────────────────────────────────────────────────────┤
│ Search agents                                                  │
│                                                                │
│ ▌ build        The default agent. Executes tools on request    │
│   plan         Read-only agent for exploring the codebase      │
│   reviewer.cn  Review small changes (Chinese prompt)           │
│   reviewer     Review small changes for correctness            │
│ /agents · primary agents only; subagents open with ↓           │
└────────────────────────────────────────────────────────────────┘
```

`/agents` lists only agents that can be primary; subagents such as `quick-answer` appear after pressing `↓`.

### @

```text
┌────────────────────────────────────────────────────────────────┐
│ @ mentions                                                     │
├────────────────────────────────────────────────────────────────┤
│ @commit-style     Commit message convention           skill    │
│ @commit-style-cn  Commit convention (zh)              skill    │
│ .opencode/skills/commit-style\                                 │
│ .opencode/skills/commit-style-cn\                              │
│ .opencode/skills/commit-style/SKILL.md                         │
│ .opencode/skills/commit-style-cn/SKILL.md                      │
│                                                                │
│ @commit-style                                                  │
└────────────────────────────────────────────────────────────────┘
```

Typing `@` to pick a skill also offers the files you can reference; the full primary-agent list lives under `/agents`, not in `@`.

### /hello

```text
┌────────────────────────────────────────────────────────────────┐
│ / commands                                                     │
├────────────────────────────────────────────────────────────────┤
│ /hello       Demo command that greets a given name             │
│ /hello.cn    Same demo, Chinese description (zh)               │
│                                                                │
│ /hello                                                         │
└────────────────────────────────────────────────────────────────┘
```

`/hello` completes both the English command and its `.cn` twin; each description comes from its own frontmatter.

### /review

```text
┌────────────────────────────────────────────────────────────────┐
│ / commands                                                     │
├────────────────────────────────────────────────────────────────┤
│ /review      Review a file or diff with the reviewer subagent  │
│ /review.cn   Same command, Chinese description (zh)            │
│                                                                │
│ /review                                                        │
└────────────────────────────────────────────────────────────────┘
```

`/review` sets `subagent: true`, so it runs in a background child session and leaves the main session untouched.

## Requirements

| Dependency | Used for | Notes |
| --- | --- | --- |
| OpenCode v2 | All samples | `opencode --version` should be >= 2.4; substitute the name if yours is `opencode2` |
| Python 3.8+ | Local MCP sample | The interpreter command is `python` and must be on PATH; systems with only `python3` are covered in the FAQ |
| Network | Remote MCP `context7` only | Everything else works offline |

`opencode.json` points `build` / `plan` at OpenCode's free models, so it starts without any API key. To use your own model, change `agents.build.model`.

## Quick start

```bash
git clone https://github.com/HuiqingTan/opencode-lab.git
cd opencode-lab
opencode
```

Then run the six samples once each, in order. Together they cover the five extension points above:

| # | Type this in the composer | Expected | Feature |
| --- | --- | --- | --- |
| 1 | `/hello Alice` | One line: `Hello, Alice! ...` | Command |
| 2 | `/review .opencode/commands/hello.md` | `reviewer` returns a line-numbered review in a background child session | Agent (mode: all) |
| 3 | `@commit-style write a commit message for this change` | The skill is loaded first, then it follows the repo convention | Skill |
| 4 | `use context7 to look up cleanup functions in React useEffect` | Calls the remote MCP search tool | MCP (remote) |
| 5 | `use py_text_stats to count "alpha beta"` | A local Python process returns the stats | MCP (local) |
| 6 | `call lab_echo with text ping` | Returns `[lab] ping` | Runtime Plugin |

Two command-line health checks (run inside the repo):

```bash
opencode mcp list        # context7 and python-lab should both be connected
opencode plugin list     # should list lab.hello, audit-log, protect-secrets
opencode debug agents    # should show reviewer and quick-answer
```

## Repository layout

```text
opencode-lab/
├─ opencode.json                  # MCP servers + models for built-in agents
├─ .vscode/settings.json          # let VS Code trust the opencode schema (optional)
├─ LICENSE                        # MIT
├─ NOTICE                         # copyright and license notices for referenced projects
├─ README.md                      # English (this file)
├─ README.zh-CN.md                # Chinese
├─ rag/                           # RAG demo: local BM25 -> HTTP API
│  ├─ retriever.py                # retrieval, standard library only
│  ├─ rag_server.py               # MCP server exposing rag_search
│  ├─ ask.py                      # ask opencode and print the answer
│  └─ kb/                         # knowledge base (5 Markdown notes)
└─ .opencode/
   ├─ agents/
   │  ├─ reviewer.md              # read-only code reviewer (mode: all)
   │  ├─ reviewer.cn.md           # Chinese version of the same agent
   │  ├─ quick-answer.md          # read-only Q&A agent (subagent)
   │  ├─ quick-answer.cn.md       # Chinese version of the same agent
   │  ├─ rag-answer.md            # RAG Q&A agent: must call rag_search first, no shell
   │  └─ rag-answer.cn.md         # Chinese version of the same agent
   ├─ commands/
   │  ├─ hello.md                 # /hello <name>
   │  ├─ hello.cn.md              # Chinese version, also registered as /hello.cn
   │  ├─ review.md                # /review <path> -> hand off to the reviewer child session
   │  ├─ review.cn.md             # Chinese version, also registered as /review.cn
   │  ├─ ask.md                   # /ask <question> -> routes to the rag-answer agent
   │  └─ ask.cn.md                # Chinese version, routes to rag-answer.cn
   ├─ skills/
   │  ├─ commit-style/SKILL.md    # @commit-style commit message convention (English)
   │  └─ commit-style-cn/SKILL.md # @commit-style-cn, Chinese version
   ├─ plugins/
   │  ├─ hello.js                 # custom tool lab_echo + context injection
   │  ├─ audit-log.js             # tool-call audit -> .opencode/audit.jsonl
   │  └─ protect-secrets.js       # sensitive-path guard (permission hook)
   ├─ mcp/
   │  └─ python_lab_server.py     # stdio MCP server, standard library only
   ├─ COMMANDS.md                 # command cheatsheet (English)
   └─ COMMANDS.cn.md              # command cheatsheet (Chinese)
```

## What to look at in each feature

### Agents

`reviewer` uses `mode: all`: you can pick it directly from the `Ctrl+X` `A` agent list as a primary session, or `/review` and the main agent can delegate to it as a child session. `quick-answer` uses `mode: subagent`, so it only runs when delegated and does not show up in that list — the list only contains agents that can be primary.

- Direct conversation: `Ctrl+X` `A`, pick `reviewer` (or cycle with `Shift+Tab`), then ask as usual.
- Child session: `/review <file>` runs it in the background (the command sets `subagent: true`), so the main session is not interrupted.
- Once the child session appears, press `↓` for the subagent picker and `→` to enter it; the header shows `reviewer` and its model.

Both agents deny `edit` and `shell` in `permissions`, so "read-only" is enforced by permissions, not by prompt discipline. `mode` only decides whether an agent can be selected directly; it does not change permissions.

### Commands

The body is the prompt template; frontmatter provides `description` / `agent` / `model` / `subagent`. Arguments come in as `$ARGUMENTS` (whole string) or `$1`, `$2` (positional). Saved files take effect immediately, no restart needed.

Both languages live side by side in the same directory: `hello.md` and `hello.cn.md`. OpenCode registers every `.md` under `commands/` as a command, so the Chinese files show up too, as `/hello.cn` and `/review.cn`, next to the English ones. The same applies to agents, which gain `reviewer.cn` and `quick-answer.cn` as extra selectable agents. Skills are separated by directory name (`commit-style` and `commit-style-cn`), so one never shadows the other.

### Skills

The directory name `commit-style` is the skill ID. Trigger it explicitly with `@commit-style`; the model calls the `skill` tool to load the body before answering. A natural phrase ("follow this repo's commit convention") also works, but then the model decides whether to load it, which is less reliable than `@`.

### MCP

| Name | Type | Config |
| --- | --- | --- |
| `context7` | remote | `https://mcp.context7.com/mcp` |
| `python-lab` | local | `python .opencode/mcp/python_lab_server.py` |
| `rag-kb` | local | `python rag/rag_server.py` |

The same command works on all three platforms: the interpreter is always `python`, and the path uses forward slashes (Windows accepts them too), so the config has no drive letter and no backslashes and needs no edit when you switch machines.

`python_lab_server.py` implements `initialize` / `tools/list` / `tools/call` with the standard library only, and speaks one JSON-RPC message per line. It exposes two tools: `py_text_stats` (line/word/character counts) and `py_now` (local time from the Python process, proving the code really runs locally).

Verify the protocol by hand (without OpenCode): start the server, then paste the four JSON lines below one at a time — each response appears right after you press Enter. `Ctrl+C` to exit.

```bash
python .opencode/mcp/python_lab_server.py
```

```json
{"jsonrpc":"2.0","id":1,"method":"initialize","params":{"protocolVersion":"2025-06-18"}}
{"jsonrpc":"2.0","method":"notifications/initialized"}
{"jsonrpc":"2.0","id":2,"method":"tools/list"}
{"jsonrpc":"2.0","id":3,"method":"tools/call","params":{"name":"py_text_stats","arguments":{"text":"a b"}}}
```

### Runtime Plugins

All three are v2 local plugins: `.opencode/plugins/*.js`, default export `{ id, setup(ctx) }`. Local JS needs no imports.

- `hello.js`: `ctx.tool.transform` registers `lab_echo`; `ctx.session.hook("context")` appends one line of system prompt to every request.
- `audit-log.js`: `ctx.tool.hook("execute.after")` writes every tool call as JSONL; set `OPENCODE_DISABLE_AUDIT_LOG=1` to turn it off (in PowerShell: `$env:OPENCODE_DISABLE_AUDIT_LOG=1`).
- `protect-secrets.js`: `ctx.permission.hook("evaluate")` blocks sensitive paths such as `.env`, `secrets/`, `id_rsa`, `.npmrc` before read/edit/execute. It normalizes `\` to `/`; without that it would silently fail on Windows.

If `setup()` throws, OpenCode disables the whole plugin (the log says `disabled plugin after transform failure`). Change plugins in small steps and watch the log.

## RAG demo

`rag/` shows the other direction: driving OpenCode from a script instead of typing in the TUI. Local Markdown is retrieved with BM25 (standard library only), the top chunks become the prompt context, and the answer comes back through the same v2 HTTP API the TUI uses.

```bash
cd rag
python ask.py "reviewer 的 mode 为什么是 all"
```

It prints which chunks matched, starts a throwaway `opencode serve` on a free port, asks, prints the answer, then deletes the session and stops the server. Retrieval can be checked on its own with `python retriever.py "..."`, no model call involved. Details: [rag/README.md](rag/README.md).

The same retriever is also an MCP tool, so you can ask from inside the TUI: `/ask why is reviewer mode all` switches to the `rag-answer` agent, which must call `rag_search` before answering and is not allowed to run shell commands. The command only routes; the agent holds the rules; the MCP server does the retrieval.

## Security notes

- `audit.jsonl` records only the tool name, status, argument key names, result title and a truncated error message — never argument values. The file is in `.gitignore`.
- `protect-secrets` is an extra layer, not the only boundary. Real permissions still come from the `permissions` rules and OpenCode's own confirmation flow.
- The repo contains no real credentials. `opencode.json` only references a public MCP endpoint and a local script.

## FAQ

**`quick-answer` is missing from the agent list**

It is `mode: subagent`, so it only runs when delegated and the primary-agent list will not show it; there is no slash command for it either. To select it directly, change `mode` to `all`. `reviewer` is already `all` and should appear — if it does not, check that the file is in `.opencode/agents/` and that the frontmatter starts with `---` on the first line.

**A command does not show up**

Make sure the file is in `.opencode/commands/*.md`; the opening `---` must be the first line with no indentation; quote `description` when it contains a colon, otherwise YAML parsing fails and the whole command disappears.

**`python-lab` shows not connected**

Check that `python --version` works. On Windows a bare `python` may resolve to the Microsoft Store stub (exit code 9009); install a real Python, or set the first item of `command` in `opencode.json` to an absolute path such as `C:\\Python313\\python.exe`. On macOS / Linux with only `python3`, change `python` to `python3` in the command, or add a symlink.

**Plugin or command changes have no effect**

Commands and config reload on save; plugin dependency changes or load failures need a restart. A failing plugin is disabled as a whole — check the error in the plugin dialog, then re-enable step by step.

**Free models are rate limited**

Point `agents.build.model` / `agents.plan.model` in `opencode.json` at models you already have; a command's own `model` lives in its frontmatter.

## License

Released under **MIT**, see [LICENSE](./LICENSE).
The layout and some plugin code were informed by two MIT-licensed projects; copyright notices are in [NOTICE](./NOTICE):

- [@unfrgivn/opencode-config](https://github.com/unfrgivn/opencode-config)
- [opencode-primer](https://github.com/wesammustafa/opencode-primer)

OpenCode itself is a separate MIT project; this repo only contains configuration and examples for it and does not redistribute its source.
