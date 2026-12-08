# astra-crew-plugin

Owner-invoked working toolkit for Claude Code (read-only specialist agents, a party roundtable, and code-health review), packaged as a standalone plugin for the `astraler-plugins` marketplace — completely separate from the `astragentic` delivery harness.

## Install

```text
/plugin marketplace add thientranhung/astraler-plugins
/plugin install astra-crew@astraler-plugins
```

## Roles (`plugins/astra-crew/agents/`)

| Role | Invoke | Write access | Scope |
|---|---|---|---|
| `architect` | `claude --agent architect` (or `astra-crew:architect`) | Read-only (`Read, Grep, Glob, WebFetch, WebSearch`) | System architecture (`arch-spine` / `arch-epic`), API & webhook contracts, schema/migration safety, build-vs-buy evaluations, technical RFCs. Advises and proposes; `docu` / `shaper` write the final docs/specs. |
| `security` | `claude --agent security` (or `astra-crew:security`) | Read-only (`Read, Grep, Glob, WebFetch, WebSearch`) | Threat modeling (trust boundaries + STRIDE), OWASP Top 10 / API / LLM Top 10 review, auth/IDOR/SSRF/privacy/supply-chain hardening. |
| `ux-designer` | `claude --agent ux-designer` (or `astra-crew:ux-designer`) | Read-only (`Read, Grep, Glob, WebFetch, WebSearch, Skill`) | Wraps installed `astra-ui` + `astraler-ui-anti-slop` skills (never duplicates their rules) with 6-state UX coverage, named-protagonist flows, and WCAG 2.2 AA accessibility review. |

## Skill (`plugins/astra-crew/skills/`)

- **`party`** (`/astra-crew:party`): Peer **Agent Team** roundtable (`SendMessage` between specialists, never nested subagents) to debate cross-cutting design decisions and converge on a concrete recommendation for the owner.
- **`code-health`** (`/astra-crew:code-health [--full | sổ] [sub-path]`): whole-codebase code-quality review. A bundled scan (`scripts/scan.py`: size, git churn and co-change, per-function complexity/length/params via Go `go/ast` or the project's eslint; missing tools reported as "chưa đo") picks where to read. Read-only subagents then read that code for god files, SRP and cohesion/coupling problems, shallow modules, long or complex functions, duplication and dead code. The output is `report.md` with findings at file:line, evidence and a refactor, tiered Strong / Worth exploring / Speculative. Each finding names the test that guards its fix, or the characterisation test to write first; duplication findings name why the copy exists. A ledger (`ledger.md`, stable `CH-nn` IDs, statuses mở / ticket / đã sửa / bỏ / hoãn / sai) carries findings between runs: later runs read only what changed since the last run, re-check open findings and report mới / vẫn còn / đã sửa. It never edits the target repo and sets no file-size rules. Requires `python3`; Go metrics need `go`, JS/TS metrics need the project's eslint.

## Guardrails

- **Owner-invoked only**: every agent description forbids automatic spawning by delivery pipeline roles (`thomas`, `ba`, `shaper`, `builder`, `quick-builder`, `dev`, `qa`, `pr-reviewer`); every skill (`party`, `code-health`) sets `disable-model-invocation: true` so only the owner's slash command starts it.
- **Agents read-only, skills owner-run**: skills run in the owner's own session; `code-health` writes only its report folder and its ledger.
- **No pipeline name collisions**: role names never overlap with Astragentic's 8 pipeline roles.
- **100% read-only enforced via frontmatter `tools:`**: Claude Code enforces read-only directly for every role (`architect`, `security`, `ux-designer`) without modifying Astragentic's `hook-git-guard.py`. Formal doc authoring remains with the owner's personal `~/.claude/agents/docu.md`.
