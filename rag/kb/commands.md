# Commands

## 命令放在哪里

自定义命令是 Markdown 文件，放在 `.opencode/commands/` 目录下，文件名就是命令名。

`hello.md` 对应 `/hello`，`review.md` 对应 `/review`。

frontmatter 里可以写 `description`、`agent`、`model`；正文就是发给模型的提示词。

## 参数占位符

正文里可以用 `$1`、`$2` 这样的占位符接收参数。

`hello.md` 的正文是 `Reply with exactly one line: "Hello, $1! ..."`，所以输入 `/hello Alice` 时，`$1` 会被替换成 `Alice`。

没有传参数时占位符保持原样，模型会看到 `$1` 本身。

## 命令可以指定 agent

在 frontmatter 写 `agent: reviewer`，这条命令产生的请求就交给 reviewer 处理。

`/review` 就是这样做的：它把文件路径当参数传进去，交给只读的 reviewer 去审查。

## 中文版命令

`hello.cn.md` 和 `review.cn.md` 是中文版，同样放在 `commands/` 目录，因此注册成 `/hello.cn` 和 `/review.cn` 两条独立命令。

输入 `/hello` 时补全会同时列出 `/hello` 和 `/hello.cn`。
