# 📜 ADRs, Documentation Drift & Migrations — distilled from `addyosmani/agent-skills` (`e997ac5`, v0.6.18, 2026-11-24)

> Distilled from `skills/documentation-and-adrs/SKILL.md` and `skills/deprecation-and-migration/SKILL.md` (MIT, Copyright (c) 2025 Addy Osmani). Templates compressed; ADR conventions, drift detection, Churn Rule, and expand/contract DB migration discipline preserved.

## ADRs & Documentation
Document the **why** (context, constraints, rejected alternatives, trade-offs), never what the code already says.
- **When to write an ADR**: framework/major dependency choice · data model/schema · auth strategy · API architecture · build/hosting/infra · any decision expensive to reverse.
- **Match existing convention first**: inspect repo for existing ADR location (`docs/adr/`, `docs/decisions/`, `.adr-dir`), numbering, format, and headings before applying defaults. Surface conflicts instead of inventing a second scheme.
- **Default ADR shape**: `Status` (`Proposed | Accepted | Superseded by ADR-XXX | Deprecated`) · `Date` · `Context` · `Decision` · `Alternatives Considered` (pros/cons/rejection reason per option) · `Consequences`. **Never delete old ADRs** — write a new ADR that supersedes the old one.
- **Inline comments**: explain non-obvious *why* and known gotchas only; delete commented-out code (git has history); don't leave stale TODOs.
- **Prose review**: preserve every load-bearing detail (names, numbers/units, commands, paths, caveats, uncertainty); strip fluff without upgrading uncertainty into guarantees.
- **Change logs**: append dated entries with *why*; never rewrite or collapse earlier entries.
- **Documentation drift (decide from git, not confidence)**: compare latest commit touching code vs. doc (`git merge-base --is-ancestor`). If history is divergent, rebased, or shallow → report **`can't tell`**, never report `current`.

## Deprecation & Migration
**Code is a liability, not an asset.** Every line carries ongoing test, security, and cognitive cost. Because of **Hyrum's Law**, deprecation starts at design time ("how would we remove this in 3 years?").

### Deprecation decision & rules
1. Answer 5 questions: unique value left? · consumer count? · working replacement exists? · migration cost per consumer? · 2–3 year maintenance cost of keeping it?
2. **Never deprecate without a production-proven replacement.**
3. **Default to Advisory** (warnings, docs, nudges); use **Compulsory** (hard deadline + tooling/support) only when security or maintenance cost forces it.
4. **The Churn Rule**: if you own the deprecated infra, *you* own migrating consumers (or providing backward-compatible adapters) — never announce and abandon.
5. **Zombie code** (no owner, 6+ months untouched, active consumers): cannot stay in limbo — either assign an owner or plan removal.
6. **Removal gate**: verify zero active usage (metrics/logs/deps) → delete code, tests, docs, config, and deprecation notices.

### Migration patterns
- **Strangler**: run old + new in parallel, shift traffic `0% → 10% → 50% → 100%`, remove old.
- **Adapter**: old interface delegates to new implementation while backend migrates.
- **Feature flag**: switch consumers incrementally, fast instant rollback.

### Database Schema Migrations (Expand / Contract)
Never couple a breaking schema change to a code deploy — during rollout old and new code run simultaneously. **Never rename or drop a column in place.**
1. **Expand**: add new column (nullable) / table / index (`CREATE INDEX CONCURRENTLY`) → deploy (old code ignores it).
2. **Dual-write**: app writes both old + new → deploy.
3. **Backfill**: copy old → new in **throttled batches off the hot path** (never one huge locking `UPDATE`).
4. **Switch reads**: read from new while still dual-writing → deploy and bake (instant code rollback still safe).
5. **Contract**: stop writing old, then in a **separate, later deploy** drop the old column.

Rules: additive first, destructive last and alone · every migration has a **tested `down` path** before merge · verify zero code references before dropping.
