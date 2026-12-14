# Plugins

## 插件是什么

插件是 JavaScript 模块，放在 `.opencode/plugins/` 目录，文件名就是插件 id。

它运行在 OpenCode 进程内，可以注册工具、拦截事件，比 MCP 更贴近宿主。

## V2 的写法

V2 插件导出一个对象，带 `id` 和 `setup(ctx)`。

钩子不再是返回的 hook map，而是在 `setup(ctx)` 里用 `ctx.tool.hook(...)` 注册。

项目目录不在参数里，而是 `ctx.location.directory`。

## hello 插件

`hello.js` 用 `ctx.tool.transform` 注册了一个工具 `lab_echo`，输入一段文本，返回 `[lab] ` 加上这段文本，用来演示自定义工具。

它还用 `ctx.session.hook("context")` 往每个请求的 system prompt 里追加一行说明。

在对话里说 "call lab_echo with text ping"，模型就会调用它并拿到 `[lab] ping`。

## audit-log 插件

`audit-log.js` 用 `ctx.tool.hook("execute.after", ...)` 挂钩每一次工具调用，把记录以 JSONL 追加到 `.opencode/audit.jsonl`。

一条记录包含时间、工具名、是否失败等字段，失败也走同一个钩子，靠 `event.status` 区分。

设置环境变量 `OPENCODE_DISABLE_AUDIT_LOG=1` 可以关掉它。

## protect-secrets 插件

`protect-secrets.js` 用 `ctx.permission.hook("evaluate")` 在读取、编辑、执行之前检查路径，命中 `.env`、`secrets/`、`id_rsa`、`.npmrc` 这类敏感路径就拦下。

它会把路径里的反斜杠统一成斜杠再比较，否则在 Windows 上会静默失效。

它演示的是在工具执行前做策略拦截，而不是只做事后记录。

## 怎么确认插件生效

在 TUI 里输入 `/plugins`，会列出 `audit-log`、`lab.hello`、`protect-secrets`，状态是 local。

命令行下用 `opencode plugin list` 查看。
