---
name: code-health
description: "Rà soát chất lượng code toàn bộ codebase (code quality review / maintainability audit): đọc code thật để tìm god file/object, vi phạm SRP, cohesion thấp/coupling cao, module nông, hàm quá dài/quá phức tạp/quá nhiều tham số, code lặp, dead code, lỗi bị nuốt; trả về danh sách vấn đề có file:dòng, bằng chứng và cách refactor, xếp hạng Strong / Worth exploring / Speculative. Chỉ dùng khi owner gọi đích danh (`/astra-crew:code-health`); không bao giờ tự chạy từ pipeline (thomas, ba, shaper, builder, quick-builder, dev, qa, pr-reviewer)."
argument-hint: "[đường dẫn con để giới hạn phạm vi] [ghi chú trọng tâm]"
disable-model-invocation: true
---

# Code Health: find code-quality problems in existing code

Review the **existing source** (not a diff) of the current repo and return a ranked list of **real problems**, each with file:line evidence and a concrete refactor. The scan numbers only decide **where to read**. They are never the deliverable: the owner wants problems found by reading code, not a metrics table.

Runs in the owner's main session because the scan step needs Bash. Read-only on the target repo: it writes only the report folder (step 1).

## Vocabulary

Name every finding with the owner's terms: **code smell**, **God file / God object**, **cohesion / coupling**, **SRP**, **cyclomatic / cognitive complexity**, **technical debt**, **refactoring**. For architecture findings also use the deep-module vocabulary in [references/codebase-design.md](references/codebase-design.md): **module, interface, depth, seam, adapter, leverage, locality**, the **deletion test**. The smell catalogue with "how to confirm" and "usual refactor" is in [references/smells.md](references/smells.md). Read both before step 4.

## Process

### 0. Start
- Note the start time (`date +%s`). The report states wall time, plus subagent count, tokens and tool uses from each subagent's usage line. Write these to `run-numbers.md` beside the report.
- Scope: whole repo by default. If the owner gave a sub-path or focus, use it.
- `git status --porcelain` now, and again at the end. The repo's tracked files must be unchanged.

### 1. Pick the report folder
- Default: `.scratch/code-health/<YYYY-MM-DD-HHMM>/` in the repo root, **only if** `git check-ignore -q .scratch/code-health/x` succeeds.
- Otherwise use `$TMPDIR/code-health/<repo-name>-<YYYY-MM-DD-HHMM>/` and tell the owner why. Never create or edit a `.gitignore`.

### 2. Scan (numbers = leads)
```bash
python3 "${CLAUDE_SKILL_DIR}/scripts/scan.py" --repo . --out <report-folder> [--path <sub-path>]
```
`${CLAUDE_SKILL_DIR}` is the folder holding this SKILL.md. The script prints one JSON summary line and writes `scan.json` + `reading-list.md`. It uses only what is installed: Go via `go/ast` (bundled `scripts/gofuncs`, stdlib), JS/TS via the project's own eslint, duplication via `jscpd` if present, churn and co-change via `git log`. Anything missing is recorded as **"chưa đo"**. Never estimate a missing number, and never install tools without the owner's word.

If `python3` is missing, build the reading list by hand: `git ls-files | xargs wc -l | sort -rn` for big files, `git log --since=90.days --name-only` for churn, and mark function metrics "chưa đo".

### 3. Read the project's own rules
GLOSSARY.md (domain names), ADRs (`docs/adr/` or similar), CLAUDE.md / AGENTS.md and any standards or playbook files they point to. A finding that contradicts an ADR is raised only when the friction is real and big, and is marked "contradicts ADR-n, worth reopening because …". Do not re-litigate settled decisions.

### 4. Choose reading areas
From `reading-list.md` choose **4–6 areas** (a package, a component tree, or a cluster of files that change together). Cover all of these:
- the worst functions by complexity and length,
- the largest files, **including cold giants** (big but rarely changed), which churn-only reviews skip,
- the strongest co-change pairs (hidden coupling),
- at least one area per major language or service.
Note the reason for each pick. Leave generated code, vendored code and tests out unless a finding is about them.

### 5. Read (parallel, read-only)
Spawn one **read-only** subagent per area (`Explore`, or `astra-crew:architect` for a pure architecture area), all in one message. Build each brief from [references/reader-brief.md](references/reader-brief.md) by filling its slots. Explore can run shell commands, so the template's no-write rule is what keeps the run read-only. Keep that rule word for word. The template covers:
- area paths, its leads from the reading list, GLOSSARY terms, relevant ADR titles;
- the checklist from references/smells.md;
- the rule **a number is not a finding**: open the code, say what it does wrong, or **dismiss** the lead with a reason (for example "long but linear table-driven validation, fine");
- per finding return: smell name; file:line (start–end); a short quoted or paraphrased excerpt as evidence; why it hurts **here** (bugs it invites, change cost, churn and co-change numbers if relevant); a concrete refactor (target shape, first safe step, which tests protect it); tier; effort S/M/L;
- also return **dismissed leads** (one line each) and **also noticed** items outside maintainability (swallowed errors, untested critical paths, security smells), one line each.

Do not show subagents any earlier review of this repo. They must look with fresh eyes.

### 6. Verify
Before ranking, the main session opens the cited lines of **every Strong finding** (Read / rg) and confirms the evidence: the cited code exists and says what the reader claims, cited commit SHAs exist (`git cat-file -e`), "no callers" claims hold on a full grep (no `head`). Drop or downgrade anything that does not hold. Merge duplicates across areas. In the report, mark which findings the main session verified.

### 7. Rank
Reader tiers are proposals; readers over-rate (the first trial returned 19 Strong out of 30). The main session re-tiers every finding with the rules below.
- **Strong**: verified, clear harm (bugs, repeated change cost, blocks testing), clear refactor.
- **Worth exploring**: real smell, but payoff or the right shape needs a decision.
- **Speculative**: plausible, thin evidence or a hypothetical seam (one adapter). Solid evidence with a modest payoff is Worth exploring, not Speculative.
Inside a tier, rank by impact: churn × size of the problem. A cold giant can still be Strong when the code is wrong; say plainly that it is cold.

### 8. Write `report.md` (Vietnamese prose, English technical terms)
1. **Tóm tắt**: 3–5 lines. Count per tier, the 3 things to fix first, scope, wall time.
2. **Vấn đề** (the body), one block per finding:
   `### [Tier] <smell>: <one-line problem>` · **Ở đâu** file:line · **Bằng chứng** (excerpt / what the code does) · **Vì sao hại** · **Cách sửa** (target shape, first step, tests that guard it; for architecture findings give 2–3 different shapes, design-it-twice) · **Công sức** S/M/L.
3. **Đã xem và để yên**: dismissed leads, one line each with the reason. This shows the review read the code and did not just copy numbers.
4. **Ngoài phạm vi nhưng thấy**: one line each.
5. **Chưa đo / chưa đọc**: tools missing, areas not read.
6. Appendix link to `reading-list.md` (numbers live there, not in the body).

### 9. Close
- `git status --porcelain` again and confirm tracked files are unchanged.
- Tell the owner in chat: report path, counts per tier, top 3 findings, wall time, any "chưa đo".
- Ask which findings are real work. Next vehicles, only on the owner's word: `astra-crew:architect` to design a refactor; the project's own pipeline (for example shaper) for tickets.

## Never
- Edit, format, or "quick-fix" code in the target repo. Create tickets. Edit GLOSSARY, ADRs, lint or CI config.
- Put a metrics table in the report body, or propose file-size budgets or blocking rules (owner ruling 2026-12-08).
- Report a number as a problem without reading the code behind it.
- Leave background subagents running after the report is written.
