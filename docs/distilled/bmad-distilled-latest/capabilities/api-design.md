# 🔌 API Design (Winston) — self-contained distilled version (upstream main v7.1.0 `6f79ae3`, 2026-11-30)

> Distilled from `skills/method/bmod-method/doc-templates/template-api-design.md` and `rubric-architecture.md`. Scope: durable public API, webhook, or cross-team/partner integration contract (not internal story-to-story seams inside one epic → `arch-epic`; not whole-system architecture → `arch-spine`). Machinery stripped; method preserved.

## Posture
Lock an external or cross-team API, webhook, or event contract **before consumers build against it** and breaking changes become expensive.
- Think like an **external developer integrating for the first time with no internal context**.
- Force upfront calls on the rules teams regret skipping: **idempotency, pagination, rate limits, error codes, webhook retries/signing, and deprecation windows**.
- Align conventions with existing repo or parent `arch-spine` `AD-n` rules when present.
- Opening: read any parent `arch-spine`, PRD, or existing API specs first; then ask **who consumes this surface** (public developers, B2B partners, mobile clients, peer internal teams) and **what compatibility promises apply**.

## Facilitation order (6 mandatory sections + Open questions)
1. **Consumers & use cases** — name every integrator, expected traffic/burst patterns, parent `OKR-N` / `INV-N` / `AD-n` constraints, and clear sync vs. async (REST/RPC vs. webhooks/events) boundaries.
2. **Auth, tenancy & rate limits** — auth mechanism (OAuth2, API keys, mTLS, JWT), fine-grained scopes, tenant isolation enforcement, secret rotation; rate-limit tiers, burst policy, response headers (`Retry-After`, quota headers), abuse throttling.
3. **Resources, endpoints & events** — crisp tables with exact methods, paths/topics, resource nouns, pagination strategy (cursor vs. offset), filtering, and **idempotency keys on mutating calls**. For webhooks/events: payload envelope, HMAC/signature verification, ordering guarantees, retry/backoff/DLQ behavior, and a sequence diagram for multi-step async/callback flows. Concrete JSON examples only where they fix a non-obvious envelope or webhook signature shape.
4. **Errors & edge cases** — lock **one uniform error envelope** (`code`, `message`, machine-readable `type`, `correlation`/`request_id`, field-level details) and HTTP/status mapping. Cover partial failures, validation errors, timeouts, duplicate submissions, and out-of-order deliveries so consumers handle every error class programmatically without parsing free text.
5. **Versioning & lifecycle** — versioning scheme (URL prefix, header, date-based, additive-only schema evolution), explicit definition of what constitutes a breaking change, deprecation notice policy, and sunset mechanics.
6. **Contract testing & sandbox** — sandbox/mock environment behavior, schema validation in CI, consumer-driven contract tests, and whether machine-readable companions (`openapi.yaml` / `asyncapi.yaml`) are emitted beside the doc and registered in the parent `arch-spine` Contract index.
7. **Open questions** *(optional)* — unsettled contract details with owner and target milestone.

## Done-when gate
- Auth, scopes, tenancy isolation, and rate limits are explicit.
- Every endpoint or event defines inputs, outputs, pagination, and idempotency.
- Uniform error taxonomy and webhook delivery/signing/retry semantics are settled.
- Versioning, breaking-change definition, deprecation/sunset rules, and CI contract testing are agreed.
