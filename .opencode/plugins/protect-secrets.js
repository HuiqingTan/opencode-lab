// .opencode/plugins/protect-secrets.js
// Deny any tool call that would read, write, or shell-touch a sensitive path
// (.env*, secrets/, credentials*, SSH keys, npmrc etc.)
// This is an extra safety layer, not the only security boundary.
//
// 拒绝任何读取、写入或通过 shell 触及敏感路径的调用
// （.env*、secrets/、credentials*、SSH 私钥、npmrc 等）。
// 这是额外的一层防线，不是唯一的安全边界。
//
// OpenCode V2: setup() no longer returns a hook map, and tool hooks do not
// expose raw args. The supported interception point is the permission
// `evaluate` hook, which sees the action and the resources (path or command
// string) before the tool runs. Setting effect to "deny" blocks the call and
// surfaces `message` to the model.
//
// OpenCode V2：setup() 不再返回 hook map，工具钩子也拿不到原始参数。
// 受支持的拦截点是 permission 的 `evaluate` 钩子，它在工具执行前能看到
// action 和 resources（路径或命令字符串）。把 effect 设为 "deny" 即可拦截，
// 并把 `message` 反馈给模型。

// Template files are intentionally readable (the default policy allows
// `*.env.example`), so exclude them from the `.env*` branch.
// 模板文件是有意允许读取的（默认策略放行 `*.env.example`），
// 所以把它们从 `.env*` 分支里排除。
const SENSITIVE =
  /(^|[\s\/"'=])(\.env(?!\.(?:example|sample|template)\b)(\.[^\s]*)?|secrets|credentials|id_rsa|id_ed25519|\.npmrc|\.pypirc)(\b|\/)/i;

// Resources are compared as POSIX-style paths. Without this, every Windows
// path (`C:\repo\.env`) misses the prefix class above and the guard no-ops.
// 资源按 POSIX 风格路径比较。少了这一步，所有 Windows 路径
// （如 `C:\repo\.env`）都匹配不上上面的前缀类，守卫会整体失效。
const normalize = (resource) => resource.replace(/\\/g, "/");

// read covers read; edit covers edit/write/patch; shell covers the scanner's
// command strings (including compound commands).
// read 覆盖读取；edit 覆盖 edit/write/patch；shell 覆盖扫描到的命令字符串
// （包括复合命令）。
const GUARDED_ACTIONS = new Set(["read", "edit", "shell"]);

export default {
  id: "protect-secrets",
  async setup(ctx) {
    await ctx.permission.hook("evaluate", (event) => {
      if (!GUARDED_ACTIONS.has(event.action)) return;

      // Fail closed: if the guard itself breaks, deny rather than silently
      // letting a sensitive path through.
      // 失败即拒绝：守卫自身出错时选择 deny，而不是悄悄放行敏感路径。
      try {
        const hit = event.resources
          .map((resource) => ({ raw: resource, path: normalize(resource) }))
          .find((resource) => SENSITIVE.test(resource.path));
        if (!hit) return;

        event.effect = "deny";
        event.message = `[protect-secrets] blocked ${event.action} on sensitive path: ${hit.raw.slice(0, 200)}`;
      } catch (error) {
        event.effect = "deny";
        event.message = `[protect-secrets] guard failed, denying to be safe: ${error?.message ?? "unknown error"}`;
      }
    });
  },
};
