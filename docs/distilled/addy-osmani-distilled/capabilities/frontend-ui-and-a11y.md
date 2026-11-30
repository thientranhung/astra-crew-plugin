# 🎨 Frontend UI & Accessibility — distilled from `addyosmani/agent-skills` (`e997ac5`, v0.6.18, 2026-11-24)

> Distilled from `skills/frontend-ui-engineering/SKILL.md`, `skills/accessibility-engineering/SKILL.md`, and `agents/accessibility-auditor.md` (MIT, Copyright (c) 2025 Addy Osmani). Framework/CLI boilerplate stripped; architecture, anti-AI-slop rules, and WCAG 2.2 AA audit method preserved.

## Component & State Architecture
- **Colocate** component + test + stories + custom hook + types in one folder; split components >200 lines.
- **Composition over configuration**: composable sub-components (`<Card><CardHeader>...</Card>`) beat giant prop bags.
- **Separate data fetching from presentation**: container handles loading (skeletons, not spinners for content), error (with retry), empty (actionable, never blank screen), permission; presentation renders pure props.
- **Simplest state that works**: local `useState` → lifted (2–3 siblings) → Context (read-heavy: theme/auth/locale) → URL `searchParams` (filters/pagination/shareable) → server state (React Query/SWR) → global store (Zustand/Redux). Avoid prop drilling >3 levels.
- **Verify with what the project has**: never install new test/lint frameworks just to verify; report what could not be run.

## Design System & Anti-AI-Slop Rules
- **Reference-led UI quality**: study 2–3 real reference screens → write a short design contract (screen job, primary action, required states, responsive rules, rejected patterns) → rebuild in the product's own tokens/components (never copy branding/layout verbatim).
- **Avoid AI defaults**: purple/indigo everywhere · excessive gradients · `rounded-2xl` on everything · generic hero sections · lorem ipsum copy (hides real wrapping/overflow) · equal oversized padding everywhere · uniform stock card grids · heavy layered shadows · arbitrary pixel values off the spacing scale.
- **Semantics**: semantic color tokens (`text-primary`, `bg-surface`), strict heading hierarchy (one `h1`, never skip levels), mobile-first responsive tested at `320px / 768px / 1024px / 1440px`, color never the sole indicator of state.

## Accessibility (WCAG 2.2 AA) — Audit & Remediation
Automated checks (`axe-core`, `pa11y`) are only a smoke test; manual keyboard, screen reader, and visual checks are mandatory. Fix order: **semantic HTML root cause first** (`<button>` over `<div onClick>`, `<label>`, `alt`) → **ARIA as bridge only** → **re-verify**. Follow WAI-ARIA APG patterns for menus, dialogs, tabs, listboxes, comboboxes.

### 6 Audit Axes
1. **Keyboard**: every interactive element Tab-focusable · focus order matches visual order · visible focus ring against all backgrounds (never `outline: none` without replacement; never `tabindex > 0`) · no keyboard traps · Enter/Space/Escape/Arrows work on custom widgets · modals trap focus and restore on close · skip-to-content link.
2. **Screen reader**: descriptive `alt` on content images, `alt=""` on decorative · `<label>`/`aria-label` on all inputs · labeled landmarks · logical headings · `aria-live` for dynamic updates · descriptive link/button text (no "Click here") · errors linked via `aria-describedby`/`aria-errormessage`.
3. **Color & contrast**: ≥4.5:1 body text · ≥3:1 large text (≥24px or ≥18.66px bold) and UI components · disabled states distinguishable beyond opacity alone · focus appearance ≥3:1 (SC 2.4.13 AAA, report as non-AA-blocking finding).
4. **Forms & errors**: visible label on every input (`placeholder` disappears and fails SC 3.3.2) · required indicated beyond color · specific errors programmatically bound · focusable error summary · `autocomplete` on known fields.
5. **Structure & motion**: `<html lang>`, descriptive `<title>`, touch targets ≥24×24 CSS px (SC 2.5.8 AA; 44×44 AAA), usable at 200% zoom without loss, respect `prefers-reduced-motion`, no >3 flashes/sec.
6. **AI-generated code anti-patterns**: clickable `<div>`/`<span>`, icon-only buttons without `aria-label`, color-only status, missing modal focus management, missing `aria-live`, hard-coded `px` breaking at 200% zoom.

### Auditor rules
- **Map every finding to a WCAG 2.2 Success Criterion (SC)**; if it doesn't map to an SC, label it a recommendation, not a violation.
- **AT honesty**: code reading and automated tools cannot prove what a screen reader announces. Tag AT-dependent findings `manual` with the browser + AT pair to test, and never report them as verified unless actually tested.
- Severity: **Critical** (blocks core task / keyboard trap / missing required labels → block release) · **High** (low contrast, missing info alt, no headings → fix before release) · **Medium** (current sprint) · **Low** · **Info**.
