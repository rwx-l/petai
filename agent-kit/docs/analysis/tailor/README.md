# Tailor priorities

Start with the [illustrated developer guide](../../ARCHITECTURE.md)
for the current implementation. The comparison below is a historical snapshot.

**Review gaps across conversations.** [Tailor tracks gaps](../../tailor.md#track-gaps-across-chats)
by linking evidence from chats in the same project. Ask
[Tailor](../../../skills/kitted-tailor/SKILL.md) to assess the guidance
when you want to review a gap. See the [review measurements](telemetry.md)
for examples of missed matches and the [historical benchmark](bookmarks.md)
for the earlier bookmark approach.

**Next for Petai — show which project instructions reached the agent.** Start with an explicitly selected `AGENTS.md` and record its path, revision and delivery status alongside the skill. If the required rule never reached the agent, fix delivery. If the user introduced it later, update the task. Neither case warrants rewriting a shared skill.

## Capability comparison

Local clients, 16 December 2026. The Petai column distinguishes [current behaviour](../../../../petai/README.md) from open proposals #20 and #21.

| Capability | Claude Code | Codex | OpenCode | Petai |
| --- | --- | --- | --- | --- |
| JSONL conversation storage | [Yes](https://code.claude.com/docs/en/sessions) | [Yes](https://github.com/openai/codex/blob/main/codex-rs/rollout/src/recorder.rs) | [SQLite](https://opencode.ai/docs/cli/) | #20 |
| One file per conversation | Yes | Usually | Shared database | #20 |
| Streaming responses | Yes | Yes | Yes | Available |
| Conversation history inspection | Transcript | [Stored turns](https://developers.openai.com/codex/app-server) | [Session export](https://opencode.ai/docs/cli/commands) | #20 offline |
| Automatic conversation saving | Yes | Yes | Yes | #20 opt-in, #21 default |
| Session resumption | Yes | Yes | Yes | #21 completed exchanges only |
| Conversation forking | [Yes](https://code.claude.com/docs/en/how-claude-code-works) | Yes | [Yes](https://opencode.ai/docs/build/api) | Defer |
| Automatic context compaction | Yes | [Yes](https://developers.openai.com/codex/config-reference) | [Yes](https://opencode.ai/docs/compaction/) | Defer custom handling |
| Tool calls and results | Yes | Yes | Yes | #21 metadata only, execution off |
| Project-specific history | Working directory | [Repository filter](https://developers.openai.com/codex/cli/features) | [Project or directory](https://opencode.ai/docs/cli/tui) | #21 per worktree |
| Persistent project instructions | `CLAUDE.md` or `AGENTS.md` | `AGENTS.md` | `AGENTS.md` | **Next** |
| Automatic memory | [On locally by default](https://code.claude.com/docs/en/memory) | [Opt-in](https://developers.openai.com/codex/memories) | [Plugin option](https://github.com/supermemoryai/opencode-supermemory) | Off |
| Pre-transmission sanitisation | [Can block prompts](https://code.claude.com/docs/en/hooks) | [Can block prompts](https://developers.openai.com/codex/hooks) | [Plugin can rewrite requests](https://opencode.ai/docs/build/plugins/server/) | #20 filters prompt text |
| Native `AGENTS.md` support | [Conditional fallback](https://code.claude.com/docs/en/memory) | [Yes](https://developers.openai.com/codex/guides/agents-md) | [Yes](https://opencode.ai/docs/instructions/) | **Next**, explicit first |

Blocking rejects a prompt. Filtering changes its contents. Neither guarantees that every outgoing request is sanitised.

**What can wait?** Add forking when a fresh example cannot reproduce a failure, compaction when long histories block useful work, and automatic memory once independent reviews show which lessons are worth carrying forward.
