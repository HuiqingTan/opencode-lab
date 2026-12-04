# 命令速查（.opencode/commands/）

> 本文件放在 `.opencode/` 下而不是 `commands/` 里。
> OpenCode 会把 `commands/` 下的**每个 `.md`** 注册成命令，`README.md` 会变成一个 `/README` 命令。

## 现有命令

| 命令      | 文件        | agent      | 模型            | 运行位置   | 用途                               |
| --------- | ----------- | ---------- | --------------- | ---------- | ---------------------------------- |
| `/hello`  | `hello.md`  | 当前       | 当前            | 当前会话   | 演示用：按 `$1` 回一句固定格式的话 |
| `/review` | `review.md` | `reviewer` | reviewer 配置的 | 后台子会话 | 只读代码审查，按严重度输出并带行号 |

## 语言版本

两版放在同一目录：`hello.md` 与 `hello.cn.md`。OpenCode 把每个 `.md` 都注册成命令，所以中文版也会出现，分别叫 `/hello.cn`、`/review.cn`，和英文版并存。agents 目录同理，会多出 `reviewer.cn`、`quick-answer.cn`；技能用目录名区分（`commit-style` / `commit-style-cn`）。

## 怎么选

- 要模型去看代码并下判断 → `/review`
- 想直接和审查员对话、不想每次挂命令 → `Ctrl+X A` 选中 `reviewer`（它是 `mode: all`，可当主会话；`/review` 里的 `subagent: true` 仍会强制开子会话）
- 只想临时问一句、不污染主线 → 让主 agent 委派 `quick-answer`（它没有对应命令，只作为 subagent 存在）

## 编写约定

1. **文件名即命令名**；子目录变成斜杠：`commands/team/rev.md` → `/team/rev`
2. 正文就是 prompt 模板；`description`、`agent`、`model`、`subagent` 走 frontmatter
3. 参数：`$ARGUMENTS`（整串）或 `$1`/`$2`（按空白切，引号可分组）
4. 模板里一个占位符都没有时，非空参数会追加到空行之后
5. 保存即生效，不需要重启

## 两个坑

**① 命令里的 `agent` 会连带换模型**

```
命令 model  >  命令 agent 的 model  >  当前会话 model
```

和手动切 agent（不换模型）不同，写 `agent: xxx` 会把这个 agent 的模型一并应用到当前会话。只在确实需要时写。

例外：`subagent: true` 的命令跑在子会话里，父会话的 agent 和模型都不受影响（`/review` 就属于这种）。

**② shell 块绕过权限流程**

```
!`git diff`
```

会在命令求值时直接执行，不走 agent 的工具权限。**不要把 `$ARGUMENTS` 放进 shell 块**。

## 放到全局

想让所有项目都能用，把文件挪到：

```
~/.config/opencode/commands/
```

加载优先级：全局 < 项目 < 更近的项目。自定义命令可以覆盖同名内置命令。
