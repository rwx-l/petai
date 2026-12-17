import { Plugin } from "@opencode/plugin"
import { spawn } from "node:child_process"
import { homedir } from "node:os"
import { join } from "node:path"

// The idle callback never supplies messages or changes the host's response.
export default Plugin.define({
  id: "tailor",
  async setup(ctx) {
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
