# opencode-lab

[English](README.md) | 简体中文

一个用 [OpenCode](https://opencode.ai) v2 打开就能跑的小仓库，用最小样例演示五类扩展点：

**Agents · Commands · Skills · MCP（远程 + 本地 Python）· 原生 Runtime Plugin**

不需要 `npm install`，不需要构建，也不要求先读懂 OpenCode 源码。每个样例都是几行到几十行的配置，能单独触发、单独验证。

## 界面速览

下面六个面板用等宽字符重绘了 OpenCode v2 的真实界面，内容取自本仓库的运行截图；为保持边框对齐，中文描述统一转述为英文，`(zh)` 表示该项有中文版。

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

`opencode.json` 里声明的两个服务器都握手成功：`context7` 是远程服务，`python-lab` 是本机 Python 进程。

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

`.opencode/plugins/` 下的三个本地 JS 文件，`local` 表示从仓库加载，而不是 npm 安装。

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

`/agents` 只列能当主会话的 agent；`quick-answer` 这类 subagent 要再按 `↓` 才会出现。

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

输入 `@` 补全 skill 时，会同时给出可引用的文件路径；看完整的主 agent 列表要用 `/agents`，不是在 `@` 里。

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

`/hello` 会把英文版和 `.cn` 中文版一起列出来，描述来自各自 frontmatter 的 `description`。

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

`/review` 带 `subagent: true`，回车后在后台子会话里执行，主会话不被打断。
## 环境要求

| 依赖 | 用途 | 说明 |
| --- | --- | --- |
| OpenCode v2 | 全部样例 | `opencode --version` 应 >= 2.4；如果你的命令叫 `opencode2`，下文自行替换 |
| Python 3.8+ | 本地 MCP 样例 | 解释器命令统一用 `python`，需在 PATH 里；只有 `python3` 的系统见「常见问题」 |
| 网络 | 仅远程 MCP `context7` | 断网时其余样例照常可用 |

`opencode.json` 默认把 `build` / `plan` 指向 OpenCode 的免费模型，不配置任何 API Key 也能启动。想换自己的模型，改 `agents.build.model` 即可。

## 快速开始

```bash
git clone https://github.com/HuiqingTan/opencode-lab.git
cd opencode-lab
opencode
```

打开后按顺序各做一次，六个样例覆盖上面五类扩展点：

| # | 在输入框里 | 预期 | 对应功能 |
| --- | --- | --- | --- |
| 1 | `/hello Alice` | 回一行 `Hello, Alice! ...` | Command |
| 2 | `/review .opencode/commands/hello.md` | 后台子会话里由 `reviewer` 输出带行号的审查结论 | Agent（mode: all） |
| 3 | `@commit-style 给这次改动写一条提交信息` | 先加载技能，再按仓库规范输出 | Skill |
| 4 | `用 context7 查一下 React useEffect 清理函数的写法` | 调用远程 MCP 的检索工具 | MCP（remote） |
| 5 | `用 py_text_stats 统计 "alpha beta" 的字数` | 由本地 Python 进程返回统计结果 | MCP（local） |
| 6 | `调用 lab_echo，text 传 ping` | 返回 `[lab] ping` | Runtime Plugin |

命令行侧的两个快速体检（在仓库目录执行）：

```bash
opencode mcp list        # context7 / python-lab 都应显示 connected
opencode plugin list     # 应列出 lab.hello、audit-log、protect-secrets
opencode debug agents    # 应看到 reviewer、quick-answer
```

## 仓库结构

```text
opencode-lab/
├─ opencode.json                  # MCP 服务器 + 内置 agent 的模型
├─ .vscode/settings.json          # 让 VS Code 信任 opencode 的 schema（可选）
├─ LICENSE                        # MIT
├─ NOTICE                         # 参考项目的版权与许可声明
├─ README.md                      # 英文说明（默认展示）
├─ README.zh-CN.md                # 中文说明（本文件）
├─ rag/                           # RAG 样例：本地 BM25 -> HTTP API
│  ├─ retriever.py                # 检索，只用标准库
│  ├─ rag_server.py               # MCP 服务，暴露 rag_search
│  ├─ ask.py                      # 提问并打印回答
│  └─ kb/                         # 知识库（5 篇 Markdown）
└─ .opencode/
   ├─ agents/
   │  ├─ reviewer.md              # 只读代码审查员（mode: all）
   │  ├─ reviewer.cn.md           # 同上的中文版
   │  ├─ quick-answer.md          # 只读问答员（subagent）
   │  ├─ quick-answer.cn.md       # 同上的中文版
   │  ├─ rag-answer.md            # RAG 问答 agent：必须先调 rag_search，无 shell 权限
   │  └─ rag-answer.cn.md         # 同上的中文版
   ├─ commands/
   │  ├─ hello.md                 # /hello <name>
   │  ├─ hello.cn.md              # 中文版，同时注册为 /hello.cn
   │  ├─ review.md                # /review <path> → 交给 reviewer 子会话
   │  ├─ review.cn.md             # 中文版，同时注册为 /review.cn
   │  ├─ ask.md                  # /ask <问题>，路由到 rag-answer
   │  └─ ask.cn.md               # 中文版，路由到 rag-answer.cn
   ├─ skills/
   │  ├─ commit-style/SKILL.md    # @commit-style 提交信息规范（英文）
   │  └─ commit-style-cn/SKILL.md # @commit-style-cn 中文版
   ├─ plugins/
   │  ├─ hello.js                 # 自定义工具 lab_echo + 上下文注入
   │  ├─ audit-log.js             # 工具调用审计 → .opencode/audit.jsonl
   │  └─ protect-secrets.js       # 敏感路径守卫（permission hook）
   ├─ mcp/
   │  └─ python_lab_server.py     # 纯标准库实现的 stdio MCP 服务
   ├─ COMMANDS.md                 # 命令速查（英文）
   └─ COMMANDS.cn.md              # 命令速查（中文）
```

## 各功能看什么

### Agents

`reviewer` 是 `mode: all`：既能在 `Ctrl+X` `A` 的 agent 列表里直接选中当主会话，也能被 `/review` 或主 agent 委派成子会话。`quick-answer` 是 `mode: subagent`，只用于被委派，所以那个列表里看不到它——列表只列能当主会话的 agent。

- 直接对话：`Ctrl+X` `A` 选中 `reviewer`（或 `Shift+Tab` 循环），像普通 agent 一样提问。
- 走子会话：`/review <文件>` 在后台子会话里跑（命令里写了 `subagent: true`），主会话不被打断。
- 子会话出现后，按 `↓` 打开 subagent 选择器、`→` 进入子会话，顶部会显示 `reviewer` 及其模型。

两个 agent 都在 `permissions` 里 deny 了 `edit` 和 `shell`，所以「只读」是权限拦出来的，不是提示词自觉。`mode` 只决定它能不能被直接选中，不改变权限。

### Commands

正文就是提示词模板，frontmatter 提供 `description` / `agent` / `model` / `subagent`。参数用 `$ARGUMENTS`（整串）或 `$1`、`$2`（按位置）。保存即生效，不用重启。

两版放在同一个目录里：`hello.md` / `hello.cn.md` 这样并排。OpenCode 把 `commands/` 下每个 `.md` 都注册成命令，所以中文版也会出现，分别是 `/hello.cn`、`/review.cn`，与英文版并存。agents 目录同理，会多出 `reviewer.cn`、`quick-answer.cn` 两个可选 agent；技能靠目录名区分（`commit-style` 与 `commit-style-cn`），互不覆盖。

### Skills

`commit-style` 的目录名就是技能 ID。用法是显式点名 `@commit-style`，模型会先调 `skill` 工具加载正文再作答。也可以换成更自然的说法（「按本仓库的提交规范写」），让模型自己判断是否加载，但那不如 `@` 稳定。

### MCP

| 名称 | 类型 | 配置 |
| --- | --- | --- |
| `context7` | remote | `https://mcp.context7.com/mcp` |
| `python-lab` | local | `python .opencode/mcp/python_lab_server.py` |
| `rag-kb` | local | `python rag/rag_server.py` |

三个系统用同一条命令：解释器都叫 `python`，路径用正斜杠（Windows 的 Node/Python 都认），所以配置里不出现盘符、不出现反斜杠，换机器不用改。

`python_lab_server.py` 只用标准库实现了 `initialize` / `tools/list` / `tools/call`，传输是「一行一条 JSON-RPC」。它提供两个工具：`py_text_stats`（统计行/词/字符）和 `py_now`（返回本机时间，用来证明代码确实跑在本地）。

手动验证协议（不起 OpenCode 也行）：启动服务后逐行粘贴下面四条 JSON，每行回车后立刻能看到响应，看完 `Ctrl+C` 退出。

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

三个插件都是 v2 的本地插件：`.opencode/plugins/*.js`，默认导出 `{ id, setup(ctx) }`，本地 JS 不需要 import 任何包。

- `hello.js`：`ctx.tool.transform` 注册 `lab_echo`，`ctx.session.hook("context")` 给每个请求追加一行系统提示。
- `audit-log.js`：`ctx.tool.hook("execute.after")` 把每次工具调用写成 JSONL；可以设环境变量 `OPENCODE_DISABLE_AUDIT_LOG=1` 关闭（PowerShell 里写 `$env:OPENCODE_DISABLE_AUDIT_LOG=1`）。
- `protect-secrets.js`：`ctx.permission.hook("evaluate")`，在读取/编辑/执行前拦下 `.env`、`secrets/`、`id_rsa`、`.npmrc` 等敏感路径。它把 `\` 归一成 `/`，否则在 Windows 上会整体失效。

插件 `setup()` 抛错会被 OpenCode 整体禁用（日志里是 `disabled plugin after transform failure`）。改插件时先小改、看日志，再继续加逻辑。

## RAG 样例

`rag/` 演示的是反方向：不在 TUI 里敲键盘，而是用脚本驱动 OpenCode。本地 Markdown 用 BM25 检索（只用标准库），命中的块拼成 prompt 上下文，回答通过 TUI 自己也在用的 v2 HTTP API 返回。

```bash
cd rag
python ask.py "reviewer 的 mode 为什么是 all"
```

运行后先打印命中的块，再在空闲端口起一个临时 `opencode serve`，提问、打印回答，最后删除会话并关掉 server。检索可以单独验证：`python retriever.py "..."`，完全不调用模型。细节见 [rag/README.zh-CN.md](rag/README.zh-CN.md)。

同一套检索器也包成了 MCP 工具，可以直接在 TUI 里问：`/ask reviewer 的 mode 为什么是 all`，它会切到 `rag-answer` agent，这个 agent 必须先调 `rag_search` 才允许作答，且没有 shell 权限。命令只负责路由，规则在 agent，检索在 MCP server。

## 安全说明

- `audit.jsonl` 只记录工具名、状态、参数键名、结果标题和截断后的错误信息，不记录参数值；该文件已加入 `.gitignore`。
- `protect-secrets` 是额外的一层防线，不是唯一的边界。真正的权限仍由 `permissions` 规则和 OpenCode 自身的确认流程决定。
- 仓库里没有任何真实凭证。`opencode.json` 只引用了公开 MCP 端点和本地脚本。

## 常见问题

**agent 列表里看不到 `quick-answer`**

它是 `mode: subagent`，只用于被委派，主 agent 列表不会列它，也没有对应的斜杠命令。想直接选中就把 `mode` 改成 `all`。`reviewer` 已是 `all`，正常应能看到——若看不到，先确认文件在 `.opencode/agents/`、frontmatter 首行是 `---`。

**命令没出现**

确认文件在 `.opencode/commands/*.md`；frontmatter 的 `---` 必须在第一行且不缩进；`description` 里有冒号时要加引号，否则 YAML 解析失败、整条命令消失。

**`python-lab` 显示 not connected**

先确认 `python --version` 能跑通。Windows 上裸 `python` 可能指向 Microsoft Store 的占位程序（退出码 9009），装一个真实 Python，或把 `opencode.json` 的 `command` 第一项换成绝对路径，例如 `C:\\Python313\\python.exe`。macOS / Linux 上如果只有 `python3`，把命令里的 `python` 改成 `python3`，或者建个软链。

**改了插件或命令没反应**

命令和配置是热重载的；插件依赖变化或加载失败时需要重开 OpenCode。插件报错会整块禁用，先在插件对话框里看错误，再逐步恢复。

**免费模型被限流**

把 `opencode.json` 里 `agents.build.model` / `agents.plan.model` 换成你已配置的模型；命令自己的 `model` 写在各自 frontmatter 里，单独改。

## 许可证

本仓库以 **MIT** 发布，见 [LICENSE](./LICENSE)。
仓库的组织方式与部分插件写法参考了两个同为 MIT 的项目，版权声明见 [NOTICE](./NOTICE)：

- [@unfrgivn/opencode-config](https://github.com/unfrgivn/opencode-config)
- [opencode-primer](https://github.com/wesammustafa/opencode-primer)

OpenCode 本身是独立项目（MIT），本仓库只包含它的配置与示例，不分发其源码。
