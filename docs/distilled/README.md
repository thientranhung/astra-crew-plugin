# Distilled Upstream Sources (`astra-crew-plugin`)

Reference-only distillations of external methodologies and agent-skill repositories that inform `plugins/astra-crew/` advisory roles (`architect`, `security`, `ux-designer`) and the `party` roundtable skill.

> **Packaging note:** This directory lives at `docs/distilled/` **outside** `plugins/astra-crew/` so that publishing via `astraler-plugins` (`git-subdir: plugins/astra-crew`) keeps the installed plugin lean and runtime-only.

## Catalog

| Source | Upstream Version / Commit | Directory | Primary Roles Informed |
|---|---|---|---|
| BMAD-METHOD | v7.1.0 (`6f79ae3`) | [`bmad-distilled-latest/`](./bmad-distilled-latest/README.md) | `architect` (`architecture.md`, `api-design.md`), `security` (`security-review.md`), `ux-designer` (`ux.md`) |
| `mattpocock/skills` (MIT) | v1.3.2 | [`mattpocock-distilled/`](./mattpocock-distilled/README.md) | `code-health` skill (`references/codebase-design.md`) |
| `addyosmani/agent-skills` | v0.6.18 (`e997ac5`) | [`addy-osmani-distilled/`](./addy-osmani-distilled/README.md) | `architect` (`api-and-interface-design.md`, `adrs-and-migrations.md`), `security` (`security-and-hardening.md`), `ux-designer` (`frontend-ui-and-a11y.md`) |

## Adding a New Upstream Distillation

When distilling another GitHub repo relevant to `astra-crew`:
1. Create a folder `docs/distilled/<source-name>-distilled/` with a `README.md` (recording upstream repo URL, tag/commit SHA, distillation date, and role mapping) plus `capabilities/*.md`.
2. Distill only actionable heuristics, checklists, and anti-patterns — never paste raw upstream boilerplate into `plugins/astra-crew/agents/`.
3. Keep all `plugins/astra-crew/agents/` strictly owner-invoked, 100% read-only, and free of duplicate UI rules (`astra-ui` / `astraler-ui-anti-slop`).
4. Update the catalog table above and [AGENTS.md](../../AGENTS.md).
