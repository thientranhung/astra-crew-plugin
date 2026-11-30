# 🔍 Code Review, Constraints & Doubt-Driven Discipline — distilled from `addyosmani/agent-skills` (`e997ac5`, v0.6.18, 2026-11-24)

> Distilled from `agents/code-reviewer.md`, `skills/constraint-driven-development/SKILL.md`, and `skills/doubt-driven-development/SKILL.md` (MIT, Copyright (c) 2025 Addy Osmani). CLI/plugin orchestration stripped; review axes, quality-bar ratchets, and fresh-context doubt loop preserved.

## Senior Code Reviewer (5 dimensions)
Read the spec/task and **review tests first** (they reveal intent and coverage). Evaluate:
1. **Correctness**: matches spec · edge cases (null/empty/boundary/error) · tests prove real behavior · races/off-by-one/state inconsistency.
2. **Readability**: understandable without explanation · clear names · flat control flow · clean grouping.
3. **Architecture**: follows existing patterns (or justifies/documents new one) · clean module boundaries, no cycles · right abstraction level · dependency direction.
4. **Security**: boundary validation · no secrets in code/logs · auth/authz checked · parameterized queries / encoded output · dependency CVEs.
5. **Performance**: no N+1 · no unbounded loops/fetches · async where needed · no needless UI re-renders · paginated lists.

Severity: **Critical** (blocks merge: security, data loss, broken behavior) · **Required** (must fix: missing test, wrong abstraction, poor error handling) · **Optional** · **Nit**. Every Critical/Required finding names `file:line` and a concrete fix; acknowledge what's done well; state uncertainty explicitly instead of guessing. **Personas never invoke other personas** — recommend deeper security/perf/a11y passes to the user/orchestrator.

## Constraint-Driven Development (`CONSTRAINTS.md`)
Prose rules fade across sessions; `CONSTRAINTS.md` makes the quality bar mechanical and diff-visible.
- **Detect before asking**: inspect stack, test runner, linters, coverage, CI, harness first; report in 2 lines; ask at most 4 questions (each with a default).
- **Floor (always enforced, zero setup)**: no new suppressions (`@ts-ignore`, `eslint-disable`, `# noqa`, `# type: ignore`, `istanbul ignore`, `nosemgrep`, `gitleaks:allow`) · no unimplemented stubs / empty `catch {}` · no skipped/deleted tests without commit reason · no secrets (`gitleaks --redact` so secrets never enter transcripts) · **never weaken `CONSTRAINTS.md` to make a change pass**.
- **Numbered dimensions**: every number names the exact command that enforces it (number without command = aspiration, not constraint). Prefer de facto tools over hand-rolled checkers. Test every gate against a deliberate violation + clean control before calling it enforced.
- **Placement by cost & diff-scoping**: fast loop (<5s, changed file: types/lint/secrets/floor) → task end (<90s: related tests, changed-line coverage) → CI/preview (security scan, deps, a11y, Lighthouse).
- **Ratchets**: when a codebase can't meet an ideal target today, record today's number and refuse to regress (`must not fall` / `must not grow`).
- **Anti-circularity**: rank checks — **External** (axe-core, osv-scanner, Lighthouse — agent can't argue) > **Project** (lint/boundary rules) > **Suite** (own tests). Ensure at least one external constraint exists.
- **Guard the bar in diff**: watch for 5 shortcuts — lowered thresholds, weakened/skipped tests, new suppressions, unfinished stubs, undiscussed exceptions (every exception needs an owner + ≤90-day expiry).

## Doubt-Driven Development (in-flight adversarial verification)
Use only for **non-trivial decisions** (branching logic, module/service boundaries, compiler-unchecked invariants like concurrency/idempotency/ordering, irreversible blast radius like prod migrations/public APIs) — never mechanical edits.
1. **CLAIM**: state the decision + why it matters in 2–3 lines (if you can't, you have a vibe, not a decision).
2. **EXTRACT**: isolate the smallest reviewable **ARTIFACT + CONTRACT**; **strip your reasoning and do NOT pass the CLAIM** (handing over conclusions biases agreement; keep contradicting evidence).
3. **DOUBT**: invoke a fresh-context reviewer with an **adversarial prompt** (*"Find what is wrong; assume the author is overconfident; do NOT validate or summarize"*). In interactive sessions, explicitly offer a **cross-model** second opinion (read-only sandbox, prompt via stdin — never shell-interpolated) and never silently skip.
4. **RECONCILE** (you stay the orchestrator; re-read artifact text against each finding): classify in precedence order — (1) **Contract misread** (fix contract) → (2) **Valid + actionable** (fix artifact, re-loop) → (3) **Valid trade-off** (document explicitly) → (4) **Noise**.
5. **STOP**: trivial findings, **3 cycles max** (escalate or decompose — never lift the bound), or user override. Watch for **doubt theater**: 2+ cycles with substantive findings and 0 actionable → stop and escalate.
