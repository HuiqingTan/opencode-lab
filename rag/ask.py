"""Minimal RAG demo: retrieve locally, answer through the OpenCode HTTP API.

最小 RAG 样例：本地检索知识库，把命中的片段拼成上下文，再通过 OpenCode 的
HTTP API 让模型基于上下文回答。

Pipeline / 流程
  question -> retriever (BM25, local) -> context -> opencode serve /api -> answer

Why a server / 为什么要起 server
  `opencode serve` exposes the v2 HTTP API on localhost. It prints a random
  password on startup; this script sets OPENCODE_SERVER_PASSWORD itself so the
  password is known in advance. Auth is HTTP basic, username `opencode`.
  `opencode serve` 在本机开一个 HTTP API，启动时会打印随机密码。脚本自己设
  OPENCODE_SERVER_PASSWORD，就不用解析输出；认证方式是 HTTP basic，用户名固定
  为 opencode。

Usage / 用法
  python ask.py "reviewer 的 mode 为什么是 all"
  python ask.py --k 5 "怎么确认插件生效"

Requires / 依赖
  Standard library only, plus the `opencode` CLI on PATH.
  只用标准库，另外需要 PATH 上有 opencode 命令。
"""

import argparse
import base64
import json
import os
import secrets
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request

from retriever import Retriever

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HERE)
USERNAME = "opencode"

PROMPT = """你是知识库问答助手。只能依据下面的【上下文】回答，不要调用任何工具，不要编造上下文之外的内容。
如果上下文里没有答案，直接说：知识库里没有这方面的内容。

【上下文】
{context}

【问题】
{question}

回答要求：中文，先给结论，再给一句依据，控制在三句话以内。"""


def pick_port():
    """Ask the OS for a free port. 让系统分配一个空闲端口。"""
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    sock.close()
    return port


def find_binary():
    binary = os.environ.get("OPENCODE_BIN")
    if binary:
        return binary
    for name in ("opencode", "opencode2"):
        path = shutil.which(name)
        if path:
            return path
    raise SystemExit("opencode not found on PATH / 找不到 opencode，请先安装或设置 OPENCODE_BIN")


class Client:
    """Thin wrapper over the v2 HTTP API. v2 HTTP API 的薄封装。"""

    def __init__(self, port, password):
        self.base = "http://127.0.0.1:%d/api" % port
        self.auth = "Basic " + base64.b64encode(
            ("%s:%s" % (USERNAME, password)).encode()
        ).decode()

    def call(self, method, path, body=None, timeout=60):
        data = None if body is None else json.dumps(body).encode("utf-8")
        request = urllib.request.Request(self.base + path, data=data, method=method)
        request.add_header("Authorization", self.auth)
        if data is not None:
            request.add_header("Content-Type", "application/json")
        with urllib.request.urlopen(request, timeout=timeout) as response:
            raw = response.read().decode("utf-8")
        return json.loads(raw) if raw else None


def start_server(port, password):
    """Start `opencode serve` and wait until the API answers. 启动并等待就绪。"""
    env = os.environ.copy()
    env["OPENCODE_SERVER_PASSWORD"] = password
    flags = 0x08000000 if os.name == "nt" else 0  # CREATE_NO_WINDOW
    process = subprocess.Popen(
        [find_binary(), "serve", "--port", str(port), "--hostname", "127.0.0.1"],
        cwd=REPO,
        env=env,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
        creationflags=flags,
    )

    client = Client(port, password)
    deadline = time.time() + 60
    while time.time() < deadline:
        if process.poll() is not None:
            raise SystemExit("opencode serve exited early / server 提前退出，端口 %d 可能被占用" % port)
        try:
            client.call("GET", "/session", timeout=3)
            return process, client
        except (urllib.error.URLError, urllib.error.HTTPError, OSError):
            time.sleep(0.5)
    process.terminate()
    raise SystemExit("server did not become ready in 60s / server 60 秒内没就绪")


def wait_answer(client, session_id, timeout):
    """Poll the message list until the assistant turn is done. 轮询到回答完成。"""
    deadline = time.time() + timeout
    while time.time() < deadline:
        payload = client.call("GET", "/session/%s/message" % session_id) or {}
        messages = payload.get("data", [])
        for message in reversed(messages):
            if message.get("type") != "assistant":
                continue
            text = "".join(
                part.get("text", "")
                for part in message.get("content", [])
                if part.get("type") == "text"
            )
            if message.get("time", {}).get("completed") and text:
                return text
        if any(m.get("type") == "idle" for m in messages):
            return ""
        time.sleep(1)
    raise SystemExit("no answer in %ds / 等待模型回答超时" % timeout)


def main():
    parser = argparse.ArgumentParser(description="Local RAG demo on top of the OpenCode HTTP API")
    parser.add_argument("question", nargs="+", help="question to ask / 要问的问题")
    parser.add_argument("--k", type=int, default=3, help="chunks to retrieve / 检索块数")
    parser.add_argument("--timeout", type=int, default=180, help="seconds to wait for the model / 等待秒数")
    args = parser.parse_args()

    question = " ".join(args.question)

    # 1. Retrieve / 检索
    retriever = Retriever(os.path.join(HERE, "kb"))
    hits = retriever.search(question, k=args.k)
    if not hits:
        print("知识库里没有相关内容 / no chunk matched the question")
        return 1

    print("=" * 12, "retrieved / 检索结果", "=" * 12)
    for rank, (score, (source, text)) in enumerate(hits, 1):
        print("%d. %-6.2f %s" % (rank, score, source))
    context = "\n\n".join("[%s]\n%s" % (source, text) for _, (source, text) in hits)

    # 2. Start the server / 启动服务
    port = pick_port()
    password = secrets.token_urlsafe(24)
    print("\n[r] opencode serve on 127.0.0.1:%d" % port)
    process, client = start_server(port, password)

    session_id = None
    try:
        session = client.call("POST", "/session", {"title": "rag-demo"}) or {}
        session_id = (session.get("data") or {}).get("id")
        if not session_id:
            raise SystemExit("failed to create session / 创建会话失败: %s" % session)

        # 3. Ask / 提问
        prompt = PROMPT.format(context=context, question=question)
        client.call("POST", "/session/%s/prompt" % session_id, {"text": prompt})
        print("[r] waiting for the model / 等待模型回答 ...")
        answer = wait_answer(client, session_id, args.timeout)

        print("\n" + "=" * 12, "answer / 回答", "=" * 12)
        print(answer.strip() or "(empty answer / 空回答)")
        return 0
    finally:
        # 4. Clean up / 收尾
        try:
            if session_id:
                client.call("DELETE", "/session/%s" % session_id, timeout=10)
        except Exception:
            pass
        process.terminate()
        try:
            process.wait(timeout=10)
        except subprocess.TimeoutExpired:
            process.kill()


if __name__ == "__main__":
    sys.exit(main())
