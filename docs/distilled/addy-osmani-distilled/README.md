# Addy Osmani's Agent Skills — distilled from upstream main, 2026-11-30

> Distilled from **`addyosmani/agent-skills`**, Copyright (c) 2025 Addy Osmani, MIT licensed.
> Upstream: <https://github.com/addyosmani/agent-skills>.
> Same treatment as `docs/bmad-distilled-latest/`: plugin/marketplace/CLI boilerplate stripped; engineering principles, threat/audit checklists, red flags, and verification rules preserved, terse. Source text for designing advisory roles or a separate plugin — nothing in `harness/` was touched.

## Source version

| Repo | Source | HEAD | Commit date | Release | License |
|---|---|---|---|---|---|
| `addyosmani/agent-skills` | GitHub API (`main`) | `e997ac5b9a74eab332d5e9793bb38a38c8cfdd74` | 2026-11-24 | `v0.6.18` | MIT |

## Capabilities

Bytes measured with `wc -c` on 2026-11-30.

| Capability | Bytes | Upstream sources | Core methods distilled |
|---|---|---|---|
| [api-and-interface-design](capabilities/api-and-interface-design.md) | 3920 | `skills/api-and-interface-design/SKILL.md` | Hyrum's Law, One-Version Rule, Contract First, boundary-only validation (incl. third-party responses), atomic unique-constrained idempotency + payload hash + retention > DLQ |
| [security-and-hardening](capabilities/security-and-hardening.md) | 5366 | `skills/security-and-hardening/SKILL.md`, `agents/security-auditor.md` | Threat Model First (trust boundaries + STRIDE), 3-tier boundary rules, SSRF DNS/IP rules, derived-path destructive op guards, supply chain, privacy/erasure, OWASP LLM Top 10, auditor severity |
| [frontend-ui-and-a11y](capabilities/frontend-ui-and-a11y.md) | 4766 | `skills/frontend-ui-engineering/SKILL.md`, `skills/accessibility-engineering/SKILL.md`, `agents/accessibility-auditor.md` | Composition over configuration, state ladder, reference-led UI & anti-AI-slop rules, 6-axis WCAG 2.2 AA audit, SC-mapped findings & AT-honesty rule |
| [performance-optimization](capabilities/performance-optimization.md) | 4383 | `skills/performance-optimization/SKILL.md`, `agents/web-performance-auditor.md` | **Metric-Honesty Rule** (never fabricate CWV from static code; lab ≠ field), `MEASURE → IDENTIFY → FIX → VERIFY → GUARD`, `EXPLAIN ANALYZE` & pool/cache rules, neutral = revert + attempt ledger |
| [adrs-and-migrations](capabilities/adrs-and-migrations.md) | 4132 | `skills/documentation-and-adrs/SKILL.md`, `skills/deprecation-and-migration/SKILL.md` | Convention-first ADRs, git-based doc drift (`can't tell` on shallow/rebased), Churn Rule, Strangler/Adapter/Flag migrations, Expand/Contract DB schema migrations |
| [code-review-and-discipline](capabilities/code-review-and-discipline.md) | 4950 | `agents/code-reviewer.md`, `skills/constraint-driven-development/SKILL.md`, `skills/doubt-driven-development/SKILL.md` | 5-axis code review (tests first), `CONSTRAINTS.md` floor/ratchets/anti-circularity, in-flight Doubt-Driven loop (CLAIM → EXTRACT without reasoning → adversarial fresh-context DOUBT → RECONCILE → 3-cycle cap) |
| **Total** | **27517** | | 6 distilled capability files (combining 9 skills + 4 auditor agents) |

## Candidate advisory role mapping (for discussion)

- **`architect`**: BMAD `architecture.md` + `api-design.md` + Addy `api-and-interface-design.md` + `adrs-and-migrations.md`
- **`security`**: Addy `security-and-hardening.md` + BMAD `security-review.md`
- **`ux-designer`**: BMAD `ux.md` + Addy `frontend-ui-and-a11y.md`
- **`perf-auditor`** *(optional, or lens in `architect`/`dev`)*: Addy `performance-optimization.md`
- **Existing role refinements (optional)**: Addy `code-review-and-discipline.md` (floor/ratchet/doubt rules, Metric-Honesty Rule)

## Folder

```
addy-osmani-distilled/
├── README.md             ← this file
└── capabilities/         ← 6 self-contained capability files
```
