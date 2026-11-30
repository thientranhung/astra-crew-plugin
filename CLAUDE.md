# CLAUDE.md

Read [AGENTS.md](./AGENTS.md) for the full project contract, role guardrails, layout, and publishing rules.

## Quick Reminders for Claude Code Sessions
- This repo builds the standalone `astra-crew` plugin (`plugins/astra-crew/`). Never touch the sibling `astragentic` harness from here.
- Every agent in `plugins/astra-crew/agents/` must stay owner-invoked only and must never share a name with Astragentic's 8 pipeline roles (`thomas`, `ba`, `shaper`, `builder`, `quick-builder`, `dev`, `qa`, `pr-reviewer`).
- Enforce 100% read-only on all agents (`architect`, `security`, `ux-designer`) via frontmatter `tools:` (formal doc authoring stays with `~/.claude/agents/docu.md`).
- Keep `party` as a peer Agent Team using named `Agent` teammates in the session's implicit team + `SendMessage({ to: "<name>" })` (no `TeamCreate`), and stop background teammates as soon as the roundtable ends.
- Before releasing or editing `astraler-plugins`, test agents locally (`claude --agent architect`, `security`, `ux-designer`) and wait for owner approval before committing or pushing.
