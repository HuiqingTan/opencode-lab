// Minimal V2 runtime plugin (opencode 2.4.4): only `id` and `setup` are required.
// 最小 V2 运行时插件（opencode 2.4.4）：只需要 id 和 setup，本地 .js 不需要任何 import。
export default {
  id: "lab.hello",
  async setup(ctx) {
    // 1) Register a new tool the model can call.
    // 1) 注册一个模型可以调用的新工具
    await ctx.tool.transform((tools) => {
      tools.add({
        name: "lab_echo",
        description: "Echo text back with a lab prefix. Used for the runtime plugin demo.",
        input: {
          type: "object",
          properties: {
            text: { type: "string", description: "Text to echo" },
          },
          required: ["text"],
          additionalProperties: false,
        },
        execute: async (args) => {
          // Fall back to a placeholder when the model sends no text.
          // 模型没传文本时用占位符兜底。
          const text = typeof args?.text === "string" ? args.text : "(no text)"
          return { content: `[lab] ${text}` }
        },
      })
    })

    // 2) Append one line to the system context of every request.
    // 2) 给每个请求的 system 上下文追加一行
    await ctx.session.hook("context", (event) => {
      event.system.push({ type: "text", text: "Runtime plugin lab.hello is active." })
    })
  },
}
