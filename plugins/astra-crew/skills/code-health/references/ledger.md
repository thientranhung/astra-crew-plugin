# Ledger format (sổ theo dõi)

One ledger per repo, kept between runs so the next run knows what was found, what became work and what the owner turned down. It replaces Matt Pocock's "offer an ADR when a candidate is rejected": code-health never writes ADRs or GLOSSARY, so rejections live here.

## Where it lives
- `.scratch/code-health/ledger.md` in the repo root, when `git check-ignore -q .scratch/code-health/x` succeeds. Local to this machine and never committed.
- Otherwise `~/.local/state/code-health/<repo-dir-name>/ledger.md` (out of the repo, survives reboots). Tell the owner which path was used. Never use `$TMPDIR` for the ledger: it gets wiped.
- Sharing it with the team (committing it) is the owner's decision. Never do it unasked.

## Shape
```markdown
# code-health ledger: <repo-dir-name>

Do /astra-crew:code-health ghi. Anh sửa cột Trạng thái bằng tay được; lần chạy sau sẽ đọc lại.

## Lần chạy
| Ngày | HEAD lúc bắt đầu | Chế độ | Phạm vi | Báo cáo | Mới / Vẫn còn / Đã sửa / Sai |
|---|---|---|---|---|---|
| 2026-12-08 17:58 | 77fa58e6b | full | . | .scratch/code-health/2026-12-08-1758/report.md | 31 / 0 / 0 / 0 |

## Vấn đề
| Mã | Bí danh | Mức | Smell: vấn đề | File | Symbol | Neo | Trạng thái | Ghi chú | Lần đầu | Lần cuối |
|---|---|---|---|---|---|---|---|---|---|---|
| CH-01 | S1 | Strong | Duplicated rule: Paid list và CSV export chạy cùng pipeline | internal/readapi/handler_paid_list.go; handler_paid_csv_export.go | handlePaidList; handlePaidCSVExport | `attachSearchAdsReadingsScoped(` | mở | | 2026-12-08 | 2026-12-08 |
```

## Columns
- Rows seeded from a report written before the ledger existed may have empty Symbol/Neo; fill them the first time the row is re-checked.
- **Mã**: `CH-nn`, assigned once, never reused, never renumbered. A new finding gets the next free number.
- **Bí danh**: the label used inside one report (S1, W4, P1), so the owner can map an old report to the ledger.
- **File / Symbol / Neo**: identity that survives line drift. File paths are repo-relative. Symbol is the function, type or component. Neo (anchor) is a short string that `rg -F` finds at the problem, such as a call or a distinctive comment. Line numbers stay in the report, not here.
- **Trạng thái**, one of:
  - `mở`: open.
  - `ticket <ID>`: became work (Jira key, PR, or owner's note).
  - `đã sửa <sha>`: the main session confirmed the problem is gone, at that commit.
  - `bỏ: <lý do>`: the owner turned it down for a lasting reason. Not raised again unless its files changed a lot (say so when re-raising).
  - `hoãn: <lý do>`: not now. Raised again on the next run.
  - `sai`: verification showed the finding was wrong. Kept so the same wrong lead is not re-reported.

## Rules for a run
1. Record the HEAD captured at step 0, not HEAD at the end (other sessions may commit during the run).
2. An open finding whose files have no diff since the last run is "vẫn còn" at zero cost. Do not re-read it.
3. An open finding whose files changed is re-checked. "Code no longer at that line" is not "fixed": follow renames (`git diff --name-status -M <last> <head>`), grep the anchor and the symbol across the repo, and read where the logic went. Outcomes:
   - problem gone: `đã sửa <sha>`;
   - part fixed (**sửa một phần**): stays `mở`; Ghi chú names the commit and what it fixed; File, Symbol and Neo are updated to the part that remains;
   - moved (**chuyển chỗ**): stays `mở`, File/Symbol/Neo updated;
   - unchanged: stays `mở`.
   In every case where the code moved or was renamed, update File, Symbol and Neo so the next run can find it.
4. A new reader finding that matches a ledger row (same smell, same symbol or anchor) keeps that row's Mã and is reported as "vẫn còn", not "mới".
5. `ticket` rows: when the ticket's code has merged, re-check like rule 3 and move to `đã sửa` only if the problem is gone.
6. Statuses change only from evidence (rule 3) or from the owner's word (step 10). Never mark `bỏ` on your own.
