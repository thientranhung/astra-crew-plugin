# 🛡️ Security Review (Winston) — self-contained distilled version (upstream main v7.1.0 `6f79ae3`, 2026-11-30)

> Distilled from `skills/method/bmod-method/doc-templates/template-security-review.md`. Scope: reviewing a system against a security standard or threat model (OWASP Top 10, OWASP API/LLM Top 10, STRIDE, SOC 2, HIPAA, PCI-DSS). Not for an incident that already happened (`postmortem`). Machinery stripped; method preserved.

## Posture
Walk the named standard or threat model **one row at a time** with the system's owner, asking how this system handles each item and **where that control is enforced**.
- **"The framework handles it" is not an answer until they name where.**
- When the system uses an LLM, RAG, agent loop, or probabilistic/ML component, explicitly probe **indirect prompt injection, pre-retrieval tenant/ACL isolation, and least-privilege tool approval gates**.
- **Evidence honesty**: record no test result, CVE, scan output, or compliance statement the user/evidence did not actually supply. In fast mode, ask once for existing evidence and mark every other row `unverified`.
- **Opening**: settle system boundary and standard/rows to walk; no brain dump — ask for evidence already in hand (architecture docs, test/scan results, known issues, accepted risks) before walking row 1.

## Facilitation order
1. **Scope & system** — what is in/out of scope, standard/threat model and rows covered, what the system does, who uses it, data sensitivity held.
2. **Architecture & data flows** — components, where data enters, moves, and rests, and the **trust boundaries** it crosses (flowchart).
3. **Key request flows** *(when auth, payment, or multi-party exchange carries risk)* — sequence across components and trust boundaries.
4. **Findings** — one subsection per category, one row per item: `Item | Status | Evidence | Severity` (for gaps).
   - **Status** must be exactly one of: `pass`, `gap`, `unverified` (nobody knows yet; the check to run is the action), `not applicable`.
   - **Severity** (for gaps): `critical`, `high`, `medium`, `low`.
5. **Risk decisions** *(when a gap will not be fixed now)* — the risk, who accepted it, why, and revisit date.
6. **Remediation plan** — table per gap: `Action | Owner | Priority | Target date/milestone`. **A gap with no owner is not planned** — ask who owns it, or move it to Risk decisions.
7. **Open questions** — what could not be checked, and who can answer.

## Done-when gate
Every chosen row has a finding; every gap has a severity and either a named remediation owner or a recorded risk acceptance; every open question names who can answer it.
