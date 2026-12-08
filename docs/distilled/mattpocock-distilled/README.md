# mattpocock/skills (distilled)

- **Upstream:** https://github.com/mattpocock/skills, plugin version 1.3.2 (local cache `~/.claude/plugins/cache/mattpocock/mattpocock-skills/1.3.2`)
- **License:** MIT, Copyright (c) 2026 Matt Pocock. The notice ships with the plugin at `plugins/astra-crew/skills/code-health/references/LICENSE-mattpocock-skills.txt`.
- **Distilled:** 2026-12-08, for the `code-health` skill.

## What was taken
From `engineering/codebase-design` (SKILL.md, DEEPENING.md, DESIGN-IT-TWICE.md) and `engineering/improve-codebase-architecture`:
- The deep-module vocabulary (module, interface, depth, seam, adapter, leverage, locality), the deletion test, "the interface is the test surface", and "one adapter = hypothetical seam".
- The dependency categories for testing a deepened module, and "replace, don't layer".
- Hot-spot scoping from git history (YAGNI), and design-it-twice.
- The Strong / Worth exploring / Speculative tiers.

Rewritten in `plugins/astra-crew/skills/code-health/references/codebase-design.md`.

## What was not taken, and why
- The HTML report with Tailwind/Mermaid from a CDN: the owner wants a plain report.md under `.scratch/`.
- Writing GLOSSARY.md and offering ADRs during a grilling loop: code-health is read-only on the target repo. Matt keeps no state between runs (the report goes to `$TMPDIR`); a rejected candidate is kept from coming back only through an ADR. code-health 0.2.1 keeps a ledger instead (`references/ledger.md`): stable IDs, the owner's rejections with reasons, and incremental runs that re-check open findings.
- "Explore organically, no rigid heuristics" alone: on inception (2026-12-08), Matt's run read the 9 files with the most commits. Of the Go functions with cyclomatic ≥ 30 (closures counted), 29 of 37 sit outside those files; for functions ≥ 150 lines it is 67 of 80. code-health adds a measured reading list that includes cold giants.
