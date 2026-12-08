---
name: party
description: "Họp bàn tròn ngang hàng kiểu Agent Team (SendMessage) giữa các chuyên gia astra-crew (architect, security, ux-designer). Chỉ dùng khi owner gọi đích danh (`/astra-crew:party`); không bao giờ tự chạy từ pipeline (thomas, ba, shaper, builder, quick-builder, dev, qa, pr-reviewer)."
argument-hint: "<quyết định cần bàn> [architect|security|ux-designer ...]"
disable-model-invocation: true
---

# Astra Crew Party — Peer Agent Team Roundtable

Run a focused, multi-perspective design roundtable using Claude Code's **implicit session team** (`Agent` with explicit `name` + peer `SendMessage({to: "<name>"})`) — **never** hub-and-spoke anonymous subagents (owner ruling 2026-10-09).

> Note: Do NOT call `TeamCreate`, `TeamDelete`, or the deprecated `team_name` parameter — the session already has a single implicit team, and every named `Agent` joins it as a peer teammate.

## When to Use
- Cross-cutting decisions where architecture, security, and UX trade off against each other (e.g., new payment/auth flow, major API or schema redesign, multi-surface feature launch).
- **Do not use** for single-domain questions — open that specialist directly (`claude --agent architect`, `security`, or `ux-designer`).

## Roster Available
Pick **2 to 3** specialists that genuinely conflict or complement each other on the topic:
- `astra-crew:architect` (`name: "architect"`) — system boundaries, API contracts, data/migration safety, build-vs-buy (read-only).
- `astra-crew:security` (`name: "security"`) — trust boundaries, STRIDE, auth/IDOR/SSRF/privacy/LLM threats (read-only).
- `astra-crew:ux-designer` (`name: "ux-designer"`) — user journeys, 6-state coverage, `astra-ui`/`astraler-ui-anti-slop`, WCAG 2.2 AA (read-only).

## Protocol
1. **Frame the brief (with the owner first):** state the exact decision to make, relevant repo files/links, and the 2–3 specialists to invite. Confirm if ambiguous.
2. **Spawn named peer teammates:** launch each chosen specialist with `Agent({ subagent_type: "astra-crew:<role>", name: "<role>", prompt: "<brief + repo file paths + peer names>" })`. Naming each agent registers them as peers in the session's implicit team so they can message each other directly via `SendMessage({ to: "<peer-name>" })`.
3. **Round 1 — Independent positions (parallel):** each teammate reads the relevant code/docs and posts their concrete position, top risks, and non-negotiables.
4. **Round 2 — Peer challenge (`SendMessage({ to: "<name>" })` directly between teammates):** teammates directly question and challenge each other's assumptions and trade-offs (e.g., `security` challenges `architect`'s trust boundary; `ux-designer` challenges `architect`'s latency/error states; `architect` pushes back on `security`'s operational complexity). Cap at **2–3 focused exchanges** so the room converges instead of looping.
5. **Synthesize for the owner:** present:
   - **Recommended decision** (with clear owner of next step)
   - **Trade-offs & disagreements** (where specialists genuinely disagreed and why)
   - **Open questions** (only what the owner must decide)
   - **Next vehicle** (e.g., hand off to `docu` for ADR/PRD, or to `shaper` for spec/tickets — never write code or cut tickets without the owner's explicit yes).
6. **Stop every background teammate immediately when the roundtable ends:** call `TaskStop` for each spawned teammate, then verify with `ListAgents` that no idle background teammates remain (owner rule: never leave idle background agents running after the job is done).
