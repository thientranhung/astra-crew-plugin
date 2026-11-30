# 🔌 API & Interface Design — distilled from `addyosmani/agent-skills` (`e997ac5`, v0.6.18, 2026-11-24)

> Distilled from `skills/api-and-interface-design/SKILL.md` (MIT, Copyright (c) 2025 Addy Osmani). Method, rules, red flags, and verification preserved; TypeScript boilerplate compressed.

## Core principles
- **Hyrum's Law**: with enough users, every observable behavior (quirks, error wording, timing, ordering) becomes a de facto contract. Expose intentionally, never leak internals, and plan deprecation at design time.
- **One-Version Rule**: extend rather than fork; multiple active versions multiply maintenance and cause diamond dependency conflicts.
- **Contract First**: define typed inputs/outputs/errors before implementation — the types *are* the documentation.
- **Consistent error semantics**: pick one uniform error envelope (`error: { code, message, details? }`) and HTTP mapping (`400/401/403/404/409/422/500`, never exposing internal stack/details). Never mix throw vs. null vs. `{ error }` across endpoints.
- **Validate at boundaries only**: validate at API routes, form handlers, env loading, and **third-party API responses (always treat external responses as untrusted data)**. Trust typed internal functions and your own DB.
- **Prefer addition over modification**: new fields are additive & optional; never change existing field types or remove fields in place.
- **Predictable naming**: REST plural nouns with no verbs (`/api/tasks`, never `/api/createTask`), `camelCase` query/response fields, `is`/`has`/`can` booleans, `UPPER_SNAKE` enums, `PATCH` for partial updates, paginate every list endpoint from day one.
- **Type patterns**: discriminated unions for state variants, separate Input vs. Output types (server-generated fields only on Output), branded ID types (`TaskId` vs. `UserId`).

## Honouring an `Idempotency-Key` (where money is lost)
Accepting the header is only the contract; careless handling is worse than no key because the client now believes retrying is safe.
1. **Derive from intent, never attempt**: client generates once and reuses on retry, or derive from an immutable identifier (`charge:v1:${orderId}`). Never `randomUUID()`, `${userId}:${amount}`, or `${orderId}:${Date.now()}`.
2. **Claim atomically**: let a **unique constraint** pick the winner (`INSERT { key, state: 'in_progress', requestHash }` → unique violation routes to replay/reject). A `SELECT` followed by `INSERT` is a TOCTOU race.
3. **Guard the payload**: same key + different request hash → fail loudly (`422 IDEMPOTENCY_KEY_REUSED`), never silently replay the first response.
4. **Decide in-flight duplicate behavior explicitly**: `409 Conflict` (simplest/safest), bounded wait, or `202` + status URL. Never let a second caller through because the first "seems stuck".
5. **Three outcomes: success, failure, and *unknown***: a timeout says nothing about whether the side effect applied. Record intent *before* calling out so crashes leave resolvable evidence.
6. **Retention from longest retry chain**: key TTL must outlive every re-delivery path (including DLQ replay a week later and provider dispute windows). Remember: queues deliver at-least-once across consumer crashes.

## Red flags
- Inconsistent response shapes or error envelopes across endpoints · list endpoints without pagination · verbs in REST URLs · unvalidated third-party API responses · `SELECT` then `INSERT` for idempotency · keys regenerated per attempt or shorter TTL than DLQ · same key silently returning prior response for a different payload.

## Verification
Typed input/output schemas · single error envelope · boundary-only validation · paginated lists · additive-only evolution · state-changing endpoints honour atomic unique-constrained idempotency (with payload hash check, explicit in-flight policy, and retention > longest retry path) or are explicitly documented as unsafe to retry.
