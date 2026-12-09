
## 7. Charter-vs-committed checklist (brief of lane b154read)

| promise | artifact | state |
|---|---|---|
| Ledger `docs/dev/ledgers/2026-12-09-b154-6a59f8296.md` with Part A / B / C and the not-read list | this file | committed |
| Part A: rule quoted with file:line | section 2.1, checkers.md:1389-1393 (rule row 2 at :1391, row 3 at :1392) | done |
| Part A rows 1-6 (quick, 2 passes), median + IQR per arm from scratch trials, load limit stated | 2.2; `partA_quick_table.md`, `quick_records.tsv` (64 ids) | done |
| Part A rows 7-14 + 15 + growers + layered-k4 from the pinned lookflip cells, per pattern x regime | 2.3; `partA_pinned_table.md` | done |
| per-cell table (arms' medians, twin IQR, ratio, verdict) | 2.2, 2.3 | done (twin IQR in the median / IQR column) |
| dropped cells by name | 2.4 | done |
| plain answer to "does U3's flip make any cell slower" | 2.5, section 0 item 1 | done: yes, 16 cell-regimes |
| Part B: one line per `$`/`\z`/`\Z` cell, old pin -> new pin, ratio, interval, stamp | 3.4 table; `partB_table.md`, `partB_cells.tsv` (both bases, ids) | done (94 comparable of 98; sentinel close in the TSV) |
| Part B: better / same / worse at the interval | 3.2 (strict 34/36/24; banded 18/69/7) | done |
| Part C: re-baseline of census-changed cells across syntax, capability, bounded, utf8, altwide with cross-pin ratios and intervals; rank both ways; attribute to K177/K178/K179/L2/refusal->compiled | 4.3, 4.4, 4.5; `partC_cells.tsv` (992 cells) | done; utf8 / capability-nocaps / unusual baselines are NOT d6c5e71a5 (no such record), stated |
| sentinel open/close drift | 4.6 | done |
| email / loglines / capability-nocaps noted | 4.7, 4.5 | done |
| the two deadline skips named | 1, 4.7 | done |
| What was NOT read | section 6 | done |
| Lane report + DRAFT O-123 incl. findings (a), (b) and the 07:37 rc=0 line | `docs/dev/lanes/b154read_report.md` | committed with this ledger |
| no store/ reports/ inbox/ outbox write | -- | none written (git status of the worktree: docs/dev/ledgers, docs/dev/measurements/2026-12-09-b154read, docs/dev/lanes only) |
| scripts re-runnable | `docs/dev/measurements/2026-12-09-b154read/*.py` (read store records and `/var/tmp/pcrecbench/b154win/scratch-store/`; intermediate pickles under `/var/tmp/pcrecbench/b154read/`, not committed) | done; full re-run ~10 min, no heavy load (single python process, no store reporter) |
