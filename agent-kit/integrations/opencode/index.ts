import { Plugin } from "@opencode/plugin"
import { spawn } from "node:child_process"
import { homedir } from "node:os"
import { join } from "node:path"

// The idle callback never supplies messages or changes the host's response.
export default Plugin.define({
  id: "tailor",
  async setup(ctx) {
    // Amend the model request only, so retrieved text never becomes a new user turn.
    await ctx.session.hook("context", async (request) => {
      const last = request.messages.at(-1)
      if (last?.role !== "user") return
      const prompt = last.content.flatMap((part) => part.type === "text" ? [part.text] : []).join("\n")
      if (!prompt.trim()) return
      try {
        const cwd = ctx.location.directory
        const child = spawn(join(homedir(), ".local/bin/tailor"), ["preflight", "opencode"], {
          cwd, stdio: ["pipe", "pipe", "ignore"], timeout: 2000,
        })
        const output = await new Promise<string>((resolve) => {
          let data = ""
          child.stdout.setEncoding("utf8")
          child.stdout.on("data", (chunk) => { data += chunk })
          child.once("error", () => resolve(""))
          child.once("close", () => resolve(data))
          child.stdin.on("error", () => {})
          child.stdin.end(JSON.stringify({ hook_event_name: "UserPromptSubmit", cwd, prompt }))
        })
        const text = JSON.parse(output || "{}").hookSpecificOutput?.additionalContext
        if (text) request.messages.push({ role: "user", content: [{ type: "text", text }] })
      } catch {
        // Missing or timed-out local context leaves the original request intact.
      }
    })
    await ctx.session.hook("experimental.idle", async ({ sessionID }) => {
      try {
        const messages = await ctx.session.context({ sessionID })
        const cwd = ctx.location.directory
        const input = JSON.stringify({
          hook_event_name: "Stop",
          session_id: sessionID,
          cwd,
          messages: messages.flatMap((message): object[] => {
            if (message.type === "user") return [{ type: "user", text: message.text }]
            if (message.type !== "assistant") return []
            const content = message.content.flatMap((part): object[] => {
              if (part.type === "text") return [{ type: "text", text: part.text }]
              if (part.type !== "tool" || part.state.status !== "completed") return []
              if (!["edit", "write", "question"].includes(part.name)) return []
              const answers = part.name === "question" ? part.state.metadata?.answers : undefined
              return [{ type: "tool", name: part.name, input: part.state.input, answers }]
            })
            return [{ type: "assistant", content }]
          }),
        })
        const child = spawn(join(homedir(), ".local/bin/tailor"), ["hook", "opencode"], {
          cwd, stdio: ["pipe", "ignore", "ignore"], timeout: 3000,
        })
        // The standalone server shuts down as soon as idle callbacks return.
        // Wait for the local queue write only. The model worker is detached.
        await new Promise<void>((resolve) => {
          child.once("error", () => resolve())
          child.once("close", () => resolve())
          child.stdin.on("error", () => {})
          child.stdin.end(input)
        })
      } catch {
        // The user can continue even if this session is no longer available.
      }
    })
  },
})
