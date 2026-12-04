// .opencode/plugins/audit-log.js
//
// OpenCode V2 plugin: append a JSONL record of every tool call to
// .opencode/audit.jsonl. Useful as an after-the-fact paper trail.
// OpenCode V2 插件：把每次工具调用以 JSONL 追加到 .opencode/audit.jsonl，
// 事后可以当审计线索用。
//
// V2 differences from the V1 example:
// V2 与 V1 示例的区别：
//   - hooks are registered from setup(ctx), not returned as a hook map
//     钩子在 setup(ctx) 里注册，而不是返回一个 hook map
//   - the project directory lives at ctx.location.directory
//     项目目录在 ctx.location.directory
//   - a single `execute.after` hook covers success and failure via event.status
//     一个 execute.after 钩子靠 event.status 同时覆盖成功和失败
//
// Toggle off with OPENCODE_DISABLE_AUDIT_LOG=1.
// 设 OPENCODE_DISABLE_AUDIT_LOG=1 可关闭。

import { appendFile, mkdir } from "node:fs/promises";
import { dirname, join } from "node:path";

export default {
  id: "audit-log",
  async setup(ctx) {
    if (process.env.OPENCODE_DISABLE_AUDIT_LOG === "1") return;

    const directory = ctx.location?.directory;
    if (!directory) return;

    const logPath = join(directory, ".opencode", "audit.jsonl");
    // Make sure .opencode/ exists in case this plugin runs in a fresh project.
    // 确保 .opencode/ 存在，以防插件在新项目里首次运行。
    await mkdir(dirname(logPath), { recursive: true });

    await ctx.tool.hook("execute.after", async (event) => {
      const failed = event.status === "error";
      const record = {
        ts: new Date().toISOString(),
        tool: event.tool,
        status: event.status,
        // Capture argument keys only — full args can be huge (file content, diffs).
        // 只记录参数名——完整参数可能很大（文件内容、diff）。
        arg_keys: event.input ? Object.keys(event.input) : [],
        title: failed ? null : event.result?.title,
        // Truncate: tool errors echo their arguments (paths, file content,
        // sometimes secrets), and this file may end up in a commit or a bug report.
        // 截断：工具报错会回显参数（路径、文件内容，有时还有密钥），
        // 而这个文件可能被提交或贴进 issue。
        error: failed ? String(event.error?.message ?? "unknown error").slice(0, 500) : null,
      };

      // An audit trail must never be able to fail the tool call it observes.
      // 审计日志绝不能让它所观察的工具调用失败。
      try {
        await appendFile(logPath, JSON.stringify(record) + "\n");
      } catch {
        // Ignore: EPERM/EBUSY on Windows is common and not the caller's problem.
        // 忽略：Windows 上 EPERM/EBUSY 很常见，也不是调用方的问题。
      }
    });
  },
};
