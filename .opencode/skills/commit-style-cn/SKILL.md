---
name: commit-style-cn
description: 本实验仓库的提交信息规范（中文版）
---

# 提交信息规范

在本仓库编写提交信息时，一律遵循以下规则。

1. 标题行：`type(scope): summary`，使用祈使语气，结尾不加句号，最长 72 个字符。
2. 允许的类型：`feat`、`fix`、`docs`、`refactor`、`test`、`chore`。
3. 正文：说明这次改动的原因，而不是复述 diff 已经呈现的内容。
4. 不要提及助手、提示词或所借助的工具。
5. 描述使用简体中文。

示例：

```
fix(parser): handle empty payloads

原代码假定至少会有一个字段。现在空载荷会返回空结果，而不是抛错。
```
