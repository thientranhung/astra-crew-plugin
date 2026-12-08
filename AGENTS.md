# astra-crew-plugin — Agent Instructions

This repository owns **`astra-crew`**, a standalone Claude Code plugin: an **owner-invoked working toolkit** that sits outside the delivery pipeline. It holds **100% read-only specialist agents** (`architect`, `security`, `ux-designer`), a peer Agent Team `party` skill, and the `code-health` skill (whole-codebase code-quality review). Agents never write; skills run in the owner's own session, and only when the owner calls them. It is published via the `astraler-plugins` marketplace (`git-subdir` at `plugins/astra-crew`) and is intentionally separate from the frozen `astragentic` delivery harness (`7.0.x`).

## Architecture & Invariants

1. **Owner-invoked only:** every agent's `description` MUST explicitly state that it is only used when invoked directly by the owner (`claude --agent <role>` or `astra-crew:<role>`) and must NEVER be auto-spawned by delivery pipeline roles (`thomas`, `ba`, `shaper`, `builder`, `quick-builder`, `dev`, `qa`, `pr-reviewer`).
2. **No pipeline name collisions:** agent names in `plugins/astra-crew/agents/` must never collide with Astragentic's 8 pipeline role names (`thomas`, `ba`, `shaper`, `builder`, `quick-builder`, `dev`, `qa`, `pr-reviewer`), because Astragentic's `hook-git-guard.py` matches `agent_type`.
3. **100% read-only via frontmatter `tools:`:** all advisory roles (`architect`, `security`, `ux-designer`) enforce read-only strictly through frontmatter `tools:` (no `Bash`, `Edit`, `Write`), never by modifying Astragentic's `hook-git-guard.py`. Formal doc authoring stays with the owner's personal `~/.claude/agents/docu.md` outside this plugin.
4. **No duplicate UI rules:** `ux-designer` wraps `astra-ui` (audit + propose only, skipping its polish/edit step because `ux-designer` is read-only) and falls back to `astraler-ui-anti-slop` in projects without `astra-ui`. Never copy their rules into `ux-designer.md`.
5. **Skills are owner-started, not model-started:** every skill sets `disable-model-invocation: true`. `code-health` runs Bash in the owner's session for its scan, writes only its report folder and its ledger (`.scratch/code-health/…` when git-ignored, else `~/.local/state/code-health/<repo>/`; the ledger is never committed and never kept in `$TMPDIR`), and never edits the target repo, tickets, GLOSSARY, ADRs, or lint/CI config. It does not propose file-size budgets or blocking rules (owner ruling 2026-12-08). Whole-codebase quality review lives only here; the Astragentic harness has no hook into it (owner ruling 2026-12-08).
6. **Peer Agent Team for `party`:** `plugins/astra-crew/skills/party/SKILL.md` spawns named peer teammates (`Agent({ subagent_type: "astra-crew:<role>", name: "<role>", ... })`) in the session's implicit team, communicates via `SendMessage({ to: "<name>" })`, and stops all background teammates immediately when done (never `TeamCreate`, never anonymous hub-and-spoke subagents; owner ruling 2026-10-09).
7. **Role boundaries:**
   - `architect` advises, evaluates trade-offs, and proposes designs/contracts; `docu` (`~/.claude/agents/docu.md`) writes formal PRDs/ADRs/docs and `shaper` writes pipeline specs/tickets.
   - Do not add `perf-auditor` or push rules back into Astragentic delivery roles until 2–3 weeks of real usage provide field counts.

## Layout

```text
.claude-plugin/marketplace.json          # Repo-level marketplace manifest
docs/distilled/                          # Reference-only upstream distillations (excluded from git-subdir plugin)
├── README.md                            # Distillation catalog & guide for future repos
├── bmad-distilled-latest/               # BMAD-METHOD v7.1.0 (6f79ae3)
└── addy-osmani-distilled/               # addyosmani/agent-skills v0.6.18 (e997ac5)
plugins/astra-crew/
├── .claude-plugin/plugin.json           # Plugin manifest (name: astra-crew)
├── agents/
│   ├── architect.md                     # Read-only: BMAD v7.1.0 Winston + Addy API/ADR/migration
│   ├── security.md                      # Read-only: Addy security-auditor/hardening + BMAD security-review
│   └── ux-designer.md                   # Read-only + Skill: wraps astra-ui/anti-slop + BMAD Sally + WCAG 2.2 AA
└── skills/
    ├── party/SKILL.md                   # Peer Agent Team roundtable
    └── code-health/                     # Whole-codebase code-quality review (owner-invoked)
        ├── SKILL.md
        ├── scripts/scan.py              # Reading list: size, churn, co-change, per-function metrics (leads, not findings)
        ├── scripts/gofuncs/             # Go AST metrics helper (stdlib only)
        └── references/                  # smells.md, codebase-design.md (distilled from Matt Pocock, MIT)
```

## Source Distillations (Reference Only)

Distilled upstream methods live locally in [`docs/distilled/`](./docs/distilled/README.md) (kept outside `plugins/astra-crew/` so the published plugin stays lean):
- [`docs/distilled/bmad-distilled-latest/`](./docs/distilled/bmad-distilled-latest/README.md) (BMAD-METHOD v7.1.0 `6f79ae3`, incl. `architecture.md`, `api-design.md`, `security-review.md`, `ux.md`)
- [`docs/distilled/addy-osmani-distilled/`](./docs/distilled/addy-osmani-distilled/README.md) (`addyosmani/agent-skills` v0.6.18 `e997ac5`)
- [`docs/distilled/mattpocock-distilled/`](./docs/distilled/mattpocock-distilled/README.md) (`mattpocock/skills` v1.3.2, MIT): source notes for `code-health`'s deep-module vocabulary

## Publishing & Verification

- Keep `.claude-plugin/marketplace.json` and `plugins/astra-crew/.claude-plugin/plugin.json` versions in sync.
- Verify live with `claude --agent astra-crew:<role>` (and bare `--agent <role>`) before publishing.
- Marketplace registration lives in `/Users/tranthien/Documents/2.DEV/2.PRIVATE/astraler-plugins/.claude-plugin/marketplace.json`.
- Do not commit, tag, or push unless explicitly asked by the owner.
