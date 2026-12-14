# b159repin report (2026-12-14, inbox I-189, [B159])

Re-pin of the whole roster 8ebbb8813 (abi 115) -> **9d90cb691 (abi 116)**, the U3 step 4 default flip. Compile-only +
targeted selfcheck clauses, all `nice -n 19 ionice -c3`; no timing, nothing in store/ or reports/. Pin built with
`testees/pcrec/pin.sh 9d90cb691` (build/pcrec-9d90cb691, in the main tree's build/).

## Decisions
- `also_pins = ["8ebbb8813", "6a59f8296"]`. 6a59f8296 stays only for arm C (`pcrec-auto-lookprod-norevend@6a59f8296`,
  the old pin's `--harness=product` lever). 8ebbb8813 is the flip's BEFORE.
- Lookprod testees: all three are KEPT in configs.toml (committed records name their derived ids) with a new
  `lever_pins = ["6a59f8296", "8ebbb8813"]` key; `adapter.binary_for` refuses them BY NAME at any pin outside it
  (so `pcrec-auto-lookprod` and `-utf8` are retired at the main pin; `-norevend` runs only as `@6a59f8296`).
  `HARNESS_LEVER_PINS` is the default set. Measured at the pin: BOTH `pcrec` and `pcrec-harness` print
  `unknown option '--harness=product'`.
- New `pcrec-auto-nolookdfa` / `-utf8` (twin arm A). `pcrec-auto-norevend` (arm B) exists.

## Results
- Deny arm vs the old default (`probe_b159repin_denyid.py`, docs/dev/measurements/2026-12-14-b159repin-denyid.tsv):
  `pcrec -fno-long-lookaround-dfa` @9d90cb691 == `pcrec` @8ebbb8813 on **846 of 846 compiled rows, v3 and v2**
  (34 refused-both, 0 differ, 880 rows). No t115 fold needed (both builds past the twin split). Caveat: the first run
  raced on a module-global PIN under 2 threads (10 spurious DIFFERS, discarded); the committed rerun is fixed.
- Both-arms census (`probe_b159repin_census.py`, MODE=flag, ...-census.tsv): 880 rows = 750 same / **96 DIFFER** / 34
  refused-both / 0 refusal movers. 96 rows = **29 patterns**: lookflip 19, syntax 6, utf8 4. At 8ebbb8813: 24 patterns
  (14/6/4). The delta is exactly the five lookflip@0.2 patterns `zw-lb-foo`, `zw-la-abc`, `run-lb-ab-c`,
  `run-nlb-ab-cd4`, `grow-la-y300` (20 rows); on the 860 shared rows every class agrees with the prep census (0
  disagreements). `syntax lka-nonatomic` differs with no lookaround TEXT.
- Registries (testees/pcrec/list_*.tsv, re-archived verbatim): axes +1 row (`span-vector-q16`, order `deny`, arm64
  vector span test, `--memfn=no-span-vector-q16`) and three description rewordings (`span-vector`, `seed primed`,
  `ctx-node product`: the lever clause gone); limits 83 rows, one description reworded (`PCREC_ANCHORED_MAX_STATES`);
  definitions (75) and schema (83) byte-identical. Shim floor stays 16.
- Selfcheck (`docs/dev/lanes/b159repin_checks.py`): run 1 (37 functions) 510 passed / 11 FAILED = 6 flip fallout (3
  lookahead STAMP_CASES, the vm_frameless finding, the fallback-bucket witness list, the b118 ctx-node cases) + 5
  worktree artefacts (cell-running clauses: subject trees ungenerated in the new worktree). Fixed (witnesses ride
  `pcrec-auto-nolookdfa`; `-fno-long-lookaround-dfa` arms added; subjects generated, gitignored). Re-run of
  check_mechanism_stamps, check_b118_ctxnode_engine_flip, check_noedge_axis, check_cc_axis, check_cflags_axis: **183
  passed, 0 FAILED**; re-run of check_b154_stamps, check_b135_two_pin_window, check_capability_roster_coverage, the
  three list_* registry checks, check_abi_floor_refusal, check_emit_size_port: **66 passed, 0 FAILED**.
- Chain preflight (b159_chain.sh): NOT dry-run -- DRYRUN=1 still executes cells, runs the quiet gate and generates
  subject trees, which is not "compile-only" on a held box. Its preflight conditions were replicated by hand:
  `pcrecbench testees` resolves pcrec-auto, -nolookdfa, -norevend, -utf8, -nolookdfa-utf8 and
  pcrec-auto-lookprod-norevend; the ARM_C grep (`^also_pins *=.*6a59f8296`) matches; configs.toml pin 9d90cb691 ==
  the PIN the chain needs.

## Charter vs committed
| item | status |
|---|---|
| 1 configs.toml (pin, also_pins, nolookdfa x2, lookprod retirement, norevend) | done, commit 1 |
| 2 adapter.py (compiler axis kept + lever_pins refusal, DENY_FLAGS comment, declined-lookaround-dfa comment; stamps read from the pin's `--list-axes`: no new ENGINE_SEL value) | done |
| 3 selfcheck b154 (clauses 2/3/4), two-pin check, check_calls docstring; targeted counts | done, counts above |
| 4 registries, catalogue 3.26 `[[pin_order]]`, rosters + patterns.rxt regenerated, roster coverage | done |
| 5 census MODE=flag archived verbatim, 24 -> 29 reconciled, deny == old default stated | done |
| 6 chain preflight names resolve; DRYRUN | names verified by hand; DRYRUN deliberately NOT run (see above) |
| 7 testees/pcrec/CLAUDE.md section, top CLAUDE.md STATUS, this report | done |

## OWED (owner: manager)
- Sidecar regeneration for catalogue 3.26 (`reports/*.interpretation.md`; reports/ was off-limits).
- A full `make check` after merge (this lane ran targeted clauses only; the 37-function slice is not `make check`).
- `tools/selfcheck.py`'s `check_list_*` etc. were run; `make check-interpret`/`check-report` were not.
- The window itself (b159win): not run, by instruction.
