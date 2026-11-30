# 🛡️ Security & Hardening + Auditor — distilled from `addyosmani/agent-skills` (`e997ac5`, v0.6.18, 2026-11-24)

> Distilled from `skills/security-and-hardening/SKILL.md` and `agents/security-auditor.md` (MIT, Copyright (c) 2025 Addy Osmani). Install/plugin plumbing stripped; threat model, controls, auditor severity, and rules preserved.

## Process: Threat Model First (before any control)
Controls bolted on without a threat model are guesses (OWASP A06:2025 Insecure Design).
1. **Map trust boundaries**: every place untrusted data crosses in — HTTP, forms, uploads, webhooks, third-party APIs, queues, **LLM output**, AND local OS values written by another party (another process's CLI/env, filenames on a shared volume, paths in a job payload). **Trust follows who *wrote* a value, not which channel delivered it.**
2. **Name the assets**: credentials, PII, payment/money movement, admin actions.
3. **Run STRIDE per boundary**: **S**poofing (auth/signatures) · **T**ampering (integrity/parameterized queries/HTTPS) · **R**epudiation (audit logs) · **I**nformation disclosure (encryption/allowlists/generic errors) · **D**oS (rate limits/size caps/timeouts) · **E**levation of privilege (authz/least privilege).
4. **Write abuse cases next to use cases** — make misuse the first test.

## Three-Tier Boundary System
- **Always do**: validate external input at boundary · parameterize all queries (never concatenate SQL/NoSQL/shell) · auto-escape output · HTTPS · bcrypt (≥12 rounds)/scrypt/argon2 · security headers (CSP from `default-src 'self'`, HSTS, X-Frame-Options, X-Content-Type-Options) · `httpOnly`, `secure`, `sameSite: 'lax'|'strict'` cookies with bounded `maxAge` · run native dependency audit against committed lockfile before release.
- **Ask human first**: new/changed auth flows · storing new PII/payment categories · new external integrations · CORS changes · file upload handlers · rate-limit changes · elevated roles/permissions.
- **Never do**: commit secrets · log secrets/tokens/cards · trust client-side validation · disable security headers · `eval()` / `innerHTML` with user data · auth tokens in `localStorage` · expose stack traces/internal errors · wildcard `*` CORS with credentials.

## High-Value Hardening Controls
- **Access control (IDOR)**: check **authorization** (resource ownership/permission) on every request, not just authentication.
- **Uploads**: allowlist MIME types, cap size, verify magic bytes (extensions prove nothing).
- **SSRF (server-side fetches)**: for any user-influenced URL (webhooks, import-from-URL, image proxies, link previews) — allowlist scheme & host, resolve **all** DNS records and reject private/loopback/link-local (`169.254.169.254`)/unique-local (IPv4+IPv6), forbid redirects; for high-risk surfaces pin resolved IP or use a filtering proxy against DNS-rebinding TOCTOU.
- **Destructive ops on derived paths**: shape check proves well-formedness, not authorization. Require all three: resolved real path (symlinks resolved) sits under an **allowlisted root** + at least one level **below** that root + **ownership evidence read before the op**. On refusal, log and stop — never fall back to a broader default path.
- **Rate limiting**: strict on auth (~10/15m); with >1 instance or serverless, back with a **shared store** (in-memory silently becomes `max × instances`).
- **Secrets**: env only, `.env.example` committed, real `.env*` gitignored; **a secret that hits a remote is compromised immediately — rotate first, then purge history.**
- **Dependencies & supply chain**: lockfile boundary unambiguous · disable/gate install scripts before first execution (never blanket-approve) · native audit triaged by **reachability** (never blind `audit fix --force`) · check typosquats, provenance, signatures (`npm/pnpm audit signatures`) — audits only catch known CVEs.
- **Personal data & privacy**: classify fields on creation (non-personal / PII / sensitive) · collect only against stated purpose (keep PII out of telemetry) · set retention TTL + real deletion path across stores, backups, caches, search indexes, analytics (flipping a soft-delete flag is not erasure) · auditable consent & DPA before sharing PII with analytics/ad/LLM vendors.
- **AI / LLM features (OWASP LLM Top 10 2025)**: treat **model output as untrusted input** (never into `eval`, SQL, shell, `innerHTML`, file path) · system prompt is **not** a security boundary (enforce permissions in code) · keep secrets, other tenants' data, and full system prompt out of context · scope tool permissions, validate tool args, confirm destructive actions · cap tokens/rate/recursion · partition RAG embeddings per tenant and validate docs before indexing.

## Auditor rules & severity
- Focus on **practical, exploitable issues**, not theoretical noise. Start from trust boundaries + STRIDE.
- Severity: **Critical** (remotely exploitable, breach/full compromise → block release) · **High** (conditional exploit, major exposure → fix before release) · **Medium** (limited/authenticated → current sprint) · **Low** (defense-in-depth → next sprint) · **Info**.
- Every Critical/High finding carries `file:line`, concrete impact, PoC/exploit scenario, and specific fix. Never suggest disabling a control as a "fix". Acknowledge strong security practices too.
