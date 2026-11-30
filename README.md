# astra-crew-plugin

Owner-invoked advisory specialist roles for Claude Code, packaged as a standalone plugin for the `astraler-plugins` marketplace — completely separate from the `astragentic` delivery harness.

## Roles (`plugins/astra-crew/agents/`)

| Role | Invoke | Write access | Scope |
|---|---|---|---|
| `architect` | `claude --agent architect` (or `astra-crew:architect`) | Read-only (`Read, Grep, Glob, WebFetch, WebSearch`) | System architecture (`arch-spine` / `arch-epic`), API & webhook contracts, schema/migration safety, build-vs-buy evaluations, technical RFCs. Advises and proposes; `docu` / `shaper` write the final docs/specs. |
| `security` | `claude --agent security` (or `astra-crew:security`) | Read-only (`Read, Grep, Glob, WebFetch, WebSearch`) | Threat modeling (trust boundaries + STRIDE), OWASP Top 10 / API / LLM Top 10 review, auth/IDOR/SSRF/privacy/supply-chain hardening. |
| `ux-designer` | `claude --agent ux-designer` (or `astra-crew:ux-designer`) | Read-only (`Read, Grep, Glob, WebFetch, WebSearch, Skill`) | Wraps installed `astra-ui` + `astraler-ui-anti-slop` skills (never duplicates their rules) with 6-state UX coverage, named-protagonist flows, and WCAG 2.2 AA accessibility review. |

## Skill (`plugins/astra-crew/skills/`)

- **`party`** (`/astra-crew:party`): Peer **Agent Team** roundtable (`SendMessage` between specialists, never nested subagents) to debate cross-cutting design decisions and converge on a concrete recommendation for the owner.

## Guardrails

- **Owner-invoked only**: every agent description forbids automatic spawning by delivery pipeline roles (`thomas`, `shaper`, `builder`, `qa`, `pr-reviewer`).
- **No pipeline name collisions**: role names never overlap with Astragentic's 8 pipeline roles.
- **100% read-only enforced via frontmatter `tools:`**: Claude Code enforces read-only directly for every role (`architect`, `security`, `ux-designer`) without modifying Astragentic's `hook-git-guard.py`. Formal doc authoring remains with the owner's personal `~/.claude/agents/docu.md`.
