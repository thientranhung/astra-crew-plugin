# Verifier brief template (step 6b)

Use when more than about 6 open ledger rows sit in files that changed since the last run. Unlike readers, the verifier IS given the old findings: its job is to judge them, not to discover new ones. Fill the <…> slots.

---
You are a read-only verifier for the repo at <repo-root>. Do NOT edit, create, or delete any file, and do not run builds, tests, formatters or installs. Read code only (Read, Grep, Glob, and read-only shell such as rg, sed -n, git log, git show, git diff).

An earlier code-quality review (at commit <last-HEAD>) recorded the open findings below. Their files have changed since (HEAD <head>). For EACH finding decide, from the code as it is now:
- "still": the problem is still there (say where now, file:line).
- "fixed": the problem itself is gone. Moving code to another file is NOT fixed: follow renames (git diff --name-status -M <last-HEAD> HEAD), grep the symbol and the anchor across the repo, read where the logic went. Name the commit that fixed it (git log -S <anchor> or git log -L).
- "partly": part of it is fixed; say what was fixed (commit) and exactly what remains (file:line, symbol).
- "moved": the same problem now lives elsewhere; give the new file, symbol and line.
The earlier report with full evidence: <path to the report that first raised each row> (read the block for each alias).

Findings:
<one line per row: Mã (alias, tier): smell and problem. File then: … Symbol: … Anchor: … Changed since: <files from the diff>>

Return one block per finding: Mã, verdict, evidence (file:line you actually read, commit SHA if fixed or partly), and one line on what remains. Every line number you cite must be one you actually read.
---
