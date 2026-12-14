# RAG 样例

在 OpenCode v2 上跑通一个最小的检索增强生成闭环：从本地 Markdown 检索，把命中的块通过 HTTP API 交给模型，打印回答。

```
问题 → kb/*.md（BM25，只用标准库）→ 带上下文的 prompt → opencode serve /api → 回答
```

## 运行

```bash
cd rag
python ask.py "reviewer 的 mode 为什么是 all"
python ask.py --k 5 "怎么确认插件生效"
```

需要 Python 3.8+，并且 `opencode` 在 `PATH` 上。不需要装任何包：`retriever.py` 只用 `re`、`math`、`collections`。

## 文件

| 文件 | 作用 |
| --- | --- |
| `retriever.py` | 把 `kb/*.md` 按 `## ` 切块，切分为英文单词 + 中文二元组，用 BM25 排序 |
| `ask.py` | 检索 top-k，拼 prompt，起 `opencode serve`，提问，轮询，打印 |
| `kb/*.md` | 知识库：五篇讲本仓库五类扩展点的笔记 |

检索可以单独调试，完全不调用模型：

```bash
python retriever.py "commit-style 什么时候加载"
```

## 在 OpenCode 里直接用

同一套检索器也包成了 MCP 工具，不用退出 TUI 就能问：

```
/ask reviewer 的 mode 为什么是 all
```

三块各管一件事：

| 组成 | 文件 | 职责 |
| --- | --- | --- |
| 命令 | `.opencode/commands/ask.md` | 只做入口：`agent: rag-answer`，正文 `$ARGUMENTS` |
| Agent | `.opencode/agents/rag-answer.md` | 管规则：先调 `rag_search`，只依据片段回答，标来源；`edit`、`shell` 全禁 |
| MCP 工具 | `rag/rag_server.py` | 真正执行检索：`kb` 路径写死，`query` 当纯文本，输出截断 |

`opencode mcp list` 里应该能看到 `rag-kb connected`。工具名是 `rag_search`，返回 `[来源] score=...` 形式的块。知识库文件一改，索引会自动重建，不用重启 server。

`/ask.cn` 走 `rag-answer.cn`，能力相同。

## 每次运行发生了什么

1. **检索**：打印 top-k 块，带 BM25 分数和来源锚点（`文件.md#标题`）。
2. **起服务**：在本机空闲端口起一个临时 `opencode serve`，密码随机生成并通过 `OPENCODE_SERVER_PASSWORD` 传入。API 用 HTTP basic 认证，用户名固定 `opencode`。
3. **提问**：`POST /api/session` 建会话，`POST /api/session/:id/prompt` 带 `{"text": ...}` 发出。prompt 里明确要求"只依据上下文回答，不要调用工具"。
4. **取回答**：脚本轮询 `GET /api/session/:id/message`，等 assistant 消息出现 `time.completed` 后取出文本，删除会话，关掉 server。

按 `opencode.json` 里配置的免费模型，一次运行约 20 秒。

## 可调项

- **知识库**：往 `kb/` 里加 `.md` 即可。每个 `## ` 标题切一块，所以小节要短、要自洽。
- **召回**：`--k`（默认 3）、`--timeout`（默认 180 秒）。
- **模型**：脚本不指定模型，用 server 的默认 agent；改 `opencode.json` 的 `agents.build.model` 即可。
- **可执行文件**：`opencode` 不在 `PATH` 时设 `OPENCODE_BIN`。

样例有意自己管理 server 生命周期：起一个、用完、关掉。如果你已经有一个 `opencode serve` 在跑，不要复用——那样"用完删会话"的清理逻辑就对不上了。
