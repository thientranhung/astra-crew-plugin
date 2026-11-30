# ⚡ Performance Optimization & Web Perf Auditor — distilled from `addyosmani/agent-skills` (`e997ac5`, v0.6.18, 2026-11-24)

> Distilled from `skills/performance-optimization/SKILL.md` and `agents/web-performance-auditor.md` (MIT, Copyright (c) 2025 Addy Osmani). Tooling CLI examples compressed; Metric-Honesty Rule, workflow, bottleneck tables, and verification preserved.

## Metric-Honesty Rule (non-negotiable)
**Never fabricate metrics.** Reading static source code cannot measure real-world LCP, INP, or CLS.
- **Quick mode (no tool artifacts)**: scan code for structural anti-patterns, mark the entire scorecard `not measured`, and tag every finding **`potential impact`**, never as a measurement.
- **Deep mode (artifacts/live capture present)**: populate scorecard only from real sources (Lighthouse JSON, PageSpeed Insights, CrUX API, DevTools trace / Chrome DevTools MCP) and label every number with its source (`Field (CrUX)`, `Lab (Lighthouse)`, `Trace (DevTools)`). **Never present lab and field numbers as interchangeable.**
- **Identify the framework/stack first** before recommending framework-specific patterns (never suggest `next/image` to Vue or `React.memo` to Svelte).

## Core Web Vitals Targets & Default Budgets
| Metric | Good | Needs Work | Poor |
|---|---|---|---|
| **LCP** | ≤ 2.5s | ≤ 4.0s | > 4.0s |
| **INP** | ≤ 200ms | ≤ 500ms | > 500ms |
| **CLS** | ≤ 0.1 | ≤ 0.25 | > 0.25 |

Default budgets: initial JS < 200KB gzipped · CSS < 50KB gzipped · above-the-fold image < 200KB · fonts < 100KB total · API p95 < 200ms · TTFB < 800ms · Lighthouse ≥ 90.

## 5-Step Optimization Loop (`MEASURE → IDENTIFY → FIX → VERIFY → GUARD`)
Don't optimize before evidence of a problem; premature optimization adds permanent maintenance cost.
1. **Measure**: synthetic (Lighthouse / DevTools trace) + RUM (`web-vitals` / CrUX) for frontend; response/query timing + APM for backend.
2. **Identify** the actual bottleneck from symptom:
   - *First load slow*: bundle size, TTFB (DNS/TLS/server queries), render-blocking CSS/JS.
   - *Sluggish interaction*: main-thread long tasks (>50ms), re-render storms, layout thrashing / forced reflow.
   - *Backend slow*: single endpoint → query plan / N+1 / missing index; all endpoints → connection pool exhaustion / CPU / memory; intermittent → lock contention / GC / external deps.
3. **Fix ONE bottleneck at a time**:
   - **Backend**: eliminate N+1 (join/include) · paginate all list endpoints with stable order · **`EXPLAIN ANALYZE` before/after any index** (bad `rows=` estimate → `ANALYZE`, not a new index; index equality columns then range/sort; partial index for rare value; every index taxes writes; revert if plan didn't improve) · **connection pool**: `instances × max` under DB ceiling (bigger pool relocates queue to DB; use pgbouncer/RDS Proxy for serverless/autoscale) · **caching**: cache only expensive + read-heavy data; include every varying input in key (tenant, locale, permissions, flags — omitting viewer leaks data); state staleness window + invalidation; guard stampede (stale-while-revalidate or single-flight); never cache balances/permissions/checkout inventory.
   - **Frontend**: explicit `width`/`height` on images/embeds (CLS); LCP image gets `fetchpriority="high"` and **no** `loading="lazy"`; modern formats (AVIF/WebP) + `srcset`/`sizes`; below-fold `loading="lazy" decoding="async"`; route-level code splitting; virtualize long lists; compositor-only animations (`transform`/`opacity`); `scheduler.yield()` in long loops; `content-visibility: auto` off-screen; preserve bfcache (no `unload`, no `Cache-Control: no-store` on HTML); watch AI anti-patterns (sequential `await` instead of `Promise.all`, over-fetching, `React.memo`/`useMemo` everywhere without profile proof).
4. **Verify (keep or revert)**: re-measure under identical conditions (cold vs. warm cache invalidates comparison), one change at a time, delta must beat run-to-run variance. **Neutral = revert** (never land unmeasured complexity). **Correctness gates the metric** (a win that breaks a test or drops needed work is a regression). **Log every attempt — kept AND reverted — in a ledger** (`Idea | Baseline → Result | Verdict | Why`) so dead ideas aren't retried later.
5. **Guard**: synthetic CI budget (median/trend to avoid flakes) + field RUM alerting on p75.
