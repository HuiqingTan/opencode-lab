# Skills

## skill 的目录结构

一个 skill 是一个目录，里面放 `SKILL.md`。目录名就是 skill 的名字。

`commit-style` 这个 skill 位于 `.opencode/skills/commit-style/SKILL.md`。

`SKILL.md` 的 frontmatter 需要 `name` 和 `description` 两个字段。

## 什么时候加载

skill 不是一直占用上下文，而是按需加载：模型根据 `description` 判断当前任务是否相关，相关才读取正文。

所以 `description` 要写清楚触发场景，而不是写一句口号。

`commit-style` 的 description 是 "Commit message convention for this lab repository"，只要涉及写提交信息就会命中。

## 怎么手动引用

在输入框里输入 `@`，补全会列出所有可用 skill，以及可引用的文件。

选中 skill 后，它的正文会先被加载，再处理你的请求，例如 `@commit-style 帮我写这次改动的提交信息`。

## 中文版 skill

`commit-style-cn` 是一个独立的目录 `.opencode/skills/commit-style-cn/SKILL.md`，内容是中文版提交规范。

因为 skill 以目录为单位，名字来自目录名，所以中文版必须单独一个目录，不能像 agent 或命令那样在同一个目录里加 `.cn.md` 后缀。
