# Agents

## reviewer

`reviewer` 是 `.opencode/agents/reviewer.md` 定义的自定义 agent，frontmatter 里写了 `mode: all`。

它的职责是审查小改动：先读指定的文件，再按严重程度列出问题，每条必须给文件路径和行号，不允许修改任何文件。

它的权限在 frontmatter 里显式收紧：`edit` 和 `shell` 两类动作对 `*` 资源都是 `deny`，所以它只能读、不能写、不能执行命令。

## quick-answer

`quick-answer` 的 `mode` 是 `subagent`，专门回答一个和主任务无关的临时问题，几句话说完就停。

它没有父会话的上下文，也没有文件和 shell 权限；如果问题依赖上下文，它会说明缺什么而不是猜。

## mode 的三种取值

`mode: all` 表示这个 agent 既能作为主 agent 直接对话，也能被别的 agent 当作 subagent 调用。

`mode: subagent` 表示它只作为子 agent 被调用，不出现在主 agent 的选择列表里。

`mode: primary` 表示它只作为主 agent 用。

## 中文版 agent

`.opencode/agents/reviewer.cn.md` 和 `quick-answer.cn.md` 是同一目录下的中文版本。

因为它们放在 `agents/` 目录里，OpenCode 会把它们注册成独立的 agent：`reviewer.cn`、`quick-answer.cn`。

所以在 `/agents` 面板里能看到四条记录，而不是两条。
