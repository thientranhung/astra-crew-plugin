---
name: code-health
description: "Rà soát chất lượng code toàn bộ codebase (code quality review / maintainability audit): đọc code thật để tìm god file/object, vi phạm SRP, cohesion thấp/coupling cao, module nông, hàm quá dài/quá phức tạp/quá nhiều tham số, code lặp, dead code, lỗi bị nuốt; trả về danh sách vấn đề có file:dòng, bằng chứng và cách refactor, xếp hạng Strong / Worth exploring / Speculative. Chỉ dùng khi owner gọi đích danh (`/astra-crew:code-health`); không bao giờ tự chạy từ pipeline (thomas, ba, shaper, builder, quick-builder, dev, qa, pr-reviewer)."
argument-hint: "[--full | sổ] [đường dẫn con] [ghi chú trọng tâm]"
disable-model-invocation: true
---

# Code Health: find code-quality problems in existing code

Review the **existing source** (not a diff) of the current repo and return a ranked list of **real problems**, each with file:line evidence, a concrete refactor and the test that guards it. The scan numbers only decide **where to read**. They are never the deliverable: the owner wants problems found by reading code, not a metrics table.

Runs in the owner's main session because the scan step needs Bash. Read-only on the target repo: it writes only the report folder and the ledger (step 1).

A **ledger** (`ledger.md`, format in [references/ledger.md](references/ledger.md)) carries findings between runs. The first run is **full**. Later runs are **incremental** by default: read only what changed since the last run, re-check open findings whose files changed, and say per finding **mới / vẫn còn / đã sửa**.

## Arguments
- none: incremental if a ledger exists, else full.
- `--full`: full run even when a ledger exists (findings still keep their ledger IDs).
- `sổ` (or `ledger`): no scan. Show the ledger summary, then record the owner's status updates (step 10) and stop.
- a sub-path and/or a focus note: limit scope as before.

## Vocabulary

Name every finding with the owner's terms: **code smell**, **God file / God object**, **cohesion / coupling**, **SRP**, **cyclomatic / cognitive complexity**, **technical debt**, **refactoring**. For architecture findings also use the deep-module vocabulary in [references/codebase-design.md](references/codebase-design.md): **module, interface, depth, seam, adapter, leverage, locality**, the **deletion test**. The smell catalogue with "how to confirm" and "usual refactor" is in [references/smells.md](references/smells.md). Read both before step 5.

## Process

### 0. Start
- Note the start time (`date +%s`) and **HEAD** (`git rev-parse HEAD`). This HEAD is what the ledger records, even if others commit during the run.
- `git status --porcelain` now, and again at the end. The repo's tracked files must be unchanged.
- Scope: whole repo by default; a sub-path or focus from the owner limits it.

### 1. Folder and ledger
- Report folder: `.scratch/code-health/<YYYY-MM-DD-HHMM>/` in the repo root, **only if** `git check-ignore -q .scratch/code-health/x` succeeds. Ledger: `.scratch/code-health/ledger.md`.
- Otherwise both go under `~/.local/state/code-health/<repo-dir-name>/`; tell the owner why. Never create or edit a `.gitignore`, and never keep the ledger in `$TMPDIR`.

### 2. Scan (numbers = leads)
```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/scan.py" --repo . --out <report-folder> [--path <sub-path>] [--since-commit <last-HEAD>]
```
Pass `--since-commit` whenever a ledger exists (last run's HEAD from its "Lần chạy" table). The scan takes seconds, so it always runs before the pre-flight below.
`${CLAUDE_SKILL_DIR}` is the folder holding this SKILL.md. The script prints one JSON summary line and writes `scan.json` + `reading-list.md`. It uses only what is installed: Go via `go/ast` (bundled `scripts/gofuncs`, stdlib), JS/TS via the project's own eslint, duplication via `jscpd` if present, churn and co-change via `git log`. With `--since-commit` it adds the files changed since the last run (renames followed). It always lists hand-written fakes and comments that admit a forced or hand-kept copy. Anything missing is **"chưa đo"**. Never estimate a missing number, and never install tools without the owner's word.

If `python3` is missing, build the reading list by hand (`git ls-files | xargs wc -l | sort -rn`, `git log --since=90.days --name-only`, `git diff --name-status -M <last> HEAD`) and mark function metrics "chưa đo".

### 3. Decide the mode (pre-flight, before spending)
- No ledger, or `--full`: **full** run. Go to step 4.
- Ledger exists: take the last run's HEAD and check it: `git merge-base --is-ancestor <last> HEAD`. If that fails (rebase, other branch), say so and propose a full run.
- Otherwise tell the owner in one short message, then wait for the answer:
  - last run date and commit, commits since (`git rev-list --count --no-merges <last>..HEAD`), source files changed (from the scan in step 2);
  - open findings in the ledger, and how many of them sit in changed files;
  - your advice: "đáng chạy" when the changed files hold real code changes or open findings, "chưa đáng" when little changed (say what would make it worth it);
  - the choice: chạy tiếp (incremental) / chạy toàn bộ / dừng.

- If the ledger has no full 0.2.1+ run yet (rows seeded from an older report, or only incremental runs), say so: the full fake parity sweep (step 5) has not run on this repo, and propose `--full` once.

### 4. Read the project's own rules
GLOSSARY.md (domain names), ADRs (`docs/adr/` or similar), CLAUDE.md / AGENTS.md and any standards or playbook files they point to. A finding that contradicts an ADR is raised only when the friction is real and big, and is marked "contradicts ADR-n, worth reopening because …". Do not re-litigate settled decisions. Ledger rows marked `bỏ` count as settled the same way.

### 5. Choose reading areas
**Full run:** pick **4–5 areas** (a package, a component tree, or a cluster of files that change together). Cover:
- the worst functions by complexity and length,
- the largest files, **including cold giants** (big but rarely changed), which churn-only reviews skip,
- the strongest co-change pairs (hidden coupling),
- at least one area per major language or service.

**Incremental run:** areas come only from the changed files. Group them into at most **4 areas**; skip clusters whose changes are trivial (one-line renames, comment-only). No changed source files means no readers: only steps 6b and 10.

**Both modes add two cross-cutting checks** (each its own reader, or folded into the area that holds the files):
- **Fake parity sweep.** Full run: every hand-written fake in the reading list, all rule-bearing methods (a large fake may need its own reader or two; list groups not reached). Incremental run: only fake methods whose fake or real side changed since the last run. For each, compare **each** method that re-implements real logic (SQL filters, ordering, limits, cooldown or time rules, uniqueness) against the real implementation, and report every place where the fake answers differently. A fake that disagrees with Postgres makes tests pass on behaviour production does not have.
- **Forced copies.** For comments that admit a forced or hand-kept copy ("outside this ticket's write-set", "kept in sync by hand", "copied from"), find the original, check whether the copies already disagree, and name **why** the copy exists (the ticket that forbade touching the shared file) and what would fold it back. Report the source of duplication, not only the copies.

Note the reason for each pick. Leave generated code, vendored code and tests out unless a finding is about them (the fakes are the exception).

### 6. Read (parallel, read-only)
**6a. Fresh readers.** Spawn one **read-only** subagent per area (`Explore`, or `astra-crew:architect` for a pure architecture area), all in one message. Build each brief from [references/reader-brief.md](references/reader-brief.md) by filling its slots. Explore can run shell commands, so the template's no-write rule is what keeps the run read-only. Keep that rule word for word. Do **not** show readers the ledger or any earlier review: they must look with fresh eyes.

**6b. Re-check open findings (incremental and `--full` with a ledger).** Ledger rows that are `mở`, `hoãn` or `ticket`:
- files unchanged since the last run: "vẫn còn", no reading;
- files changed: re-check by the rules in references/ledger.md (follow renames, grep the anchor and symbol, read where the logic went). Verdicts: **vẫn còn**, **sửa một phần** (say what was fixed, by which commit, and what remains), **đã sửa** (problem gone, commit named), **chuyển chỗ** (same problem elsewhere). Up to about 6 rows the main session does it; more than that, one verifier subagent built from [references/verifier-brief.md](references/verifier-brief.md). It **is** given those rows (this is verification, not discovery), with the same no-write rule.
- A new reader finding that is the remaining part of a ledger row keeps that row's Mã (rule 4 in references/ledger.md).

### 7. Verify (every finding gets a verdict)
The main session opens the cited lines of **every Strong finding** and of every finding it will put in the report's top list, and gives each a verdict:
- **đúng**: cited code exists and does what the reader says; SHAs exist (`git cat-file -e`); "no callers" holds on a full grep (no `head`).
- **sai**: drop it; record it in the ledger as `sai` so it is not re-reported.
- **sai phạm vi**: the problem is real but smaller or larger than claimed; restate it.
- **sai cách sửa**: the problem is real but the proposed refactor would not fix it or would break something; restate the fix.
Findings the main session did not open are tagged **[chưa kiểm]**. Merge duplicates across areas. Report the counts per verdict in run-numbers.md (it shows how much the readers got wrong).

### 8. Rank
Reader tiers are proposals; readers over-rate (the first trial returned 19 Strong out of 30). The main session re-tiers every finding:
- **Strong**: verified, clear harm (bugs, repeated change cost, blocks testing), clear refactor.
- **Worth exploring**: real smell, but payoff or the right shape needs a decision.
- **Speculative**: plausible, thin evidence or a hypothetical seam (one adapter). Solid evidence with a modest payoff is Worth exploring, not Speculative.
Inside a tier, rank by impact: churn × size of the problem. A cold giant can still be Strong when the code is wrong; say plainly that it is cold.

**Caps:** at most 8 Strong, 8 Worth exploring and 4 Speculative as full blocks. The rest go to "Còn nữa" as one line each (Mã, smell, where). A shorter report gets read.

**Incremental body rule:** full blocks go to new findings and to open rows whose evidence changed this run (sửa một phần, chuyển chỗ, or sharper evidence from a reader). Open rows with nothing new appear only in "So với lần trước", by Mã. The caps count all full blocks. The summary also states the ledger totals after this run (open rows, open Strong), so this run's counts are not mistaken for the whole picture.

### 9. Write `report.md` (Vietnamese prose, English technical terms)
1. **Tóm tắt**: 3–5 lines. Mode (full / incremental from commit X), counts per tier, the 3 things to fix first, scope, wall time.
2. **So với lần trước** (when a ledger existed): đã sửa (with commit), sửa một phần (what was fixed, what remains), chuyển chỗ, vẫn còn (in changed files by Mã; in unchanged files as a list of Mã), mới, sai.
3. **Vấn đề** (the body), one block per finding:
   `### [Tier] CH-nn <smell>: <one-line problem>  [mới | vẫn còn] [đã kiểm | chưa kiểm]`
   - **Ở đâu** file:line
   - **Bằng chứng** (excerpt / what the code does)
   - **Vì sao hại**
   - **Nguồn sinh** (duplication only: why the copy exists, for example a ticket's write-set, and why nobody folded it back)
   - **Cách sửa** (target shape, first safe step; for architecture findings 2–3 different shapes, design-it-twice)
   - **Test canh**: the existing test that pins today's behaviour, by path and name. If none exists, say "chưa có" and name the characterisation test to write **before** the refactor, and what it must pin (ordering, scope, log lines, which store a fake writes to).
   - **Công sức** S/M/L.
4. **Còn nữa**: overflow beyond the caps, one line each.
5. **Đã xem và để yên**: dismissed leads, one line each with the reason. This shows the review read the code and did not just copy numbers.
6. **Ngoài phạm vi nhưng thấy**: one line each.
7. **Chưa đo / chưa đọc**: tools missing, areas not read (in incremental mode: "chỉ đọc phần đổi từ <commit>").
8. Appendix link to `reading-list.md` (numbers live there, not in the body).

Also write `run-numbers.md`: wall time, mode, subagent count, tokens and tool uses from each subagent's usage line, verdict counts.

### 10. Ledger and close
- Update the ledger (rules in references/ledger.md): add a "Lần chạy" row with the step-0 HEAD; give new findings the next free `CH-nn`; move re-checked rows to `đã sửa <sha>` only on evidence; update "Lần cuối" for every row seen this run; add `sai` rows.
- `git status --porcelain` again and confirm tracked files are unchanged.
- Tell the owner in chat: report path, mode, counts per tier and per change (mới / vẫn còn / đã sửa), top 3 findings, wall time, any "chưa đo".
- Ask which findings are real work, which to turn down (with a lasting reason) and which to postpone. Write the answers into the ledger as `ticket <ID>`, `bỏ: <lý do>` or `hoãn: <lý do>`. Next vehicles, only on the owner's word: `astra-crew:architect` to design a refactor; the project's own pipeline (for example shaper) for tickets.

## When to run again
There is no fixed schedule. Good moments: after an epic or a batch of features merges, before planning a refactor round, or when one area keeps hurting (run it with that sub-path). Step 2 tells the owner whether enough changed to be worth the cost.

## Never
- Edit, format, or "quick-fix" code in the target repo. Create tickets. Edit GLOSSARY, ADRs, lint or CI config. Commit the ledger.
- Put a metrics table in the report body, or propose file-size budgets or blocking rules (owner ruling 2026-12-08).
- Report a number as a problem without reading the code behind it.
- Mark a ledger row `bỏ` without the owner's word, or `đã sửa` only because its lines moved.
- Leave background subagents running after the report is written.
