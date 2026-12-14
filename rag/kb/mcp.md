# MCP

## 什么是 MCP

MCP 是 Model Context Protocol，用标准协议把外部工具暴露给模型。

在 `opencode.json` 的 `mcp.servers` 里声明服务器，OpenCode 启动时会连上去，把服务器提供的工具注册给模型。

## 远程服务器 context7

`context7` 是 `type: remote`，只有一个 `url`，指向 `https://mcp.context7.com/mcp`。

它提供的是远程托管的文档检索工具，属于联网能力，断网时不可用。

## 本地服务器 python-lab

`python-lab` 是 `type: local`，`command` 是 `["python", ".opencode/mcp/python_lab_server.py"]`。

OpenCode 会用这个命令启动一个子进程，通过标准输入输出做 JSON-RPC 通信，所以脚本本身不依赖任何第三方库。

它暴露两个工具：`py_text_stats` 统计文本的字符数和词数，`py_now` 返回当前时间。

## 怎么确认连上了

在 TUI 里输入 `/mcp`，可以看到两个服务器的状态，正常的显示 Connected。

命令行下用 `opencode mcp list` 也能看到同样的结果。
