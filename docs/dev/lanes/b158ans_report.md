# b158ans -- evidence for the answer to I-187 (plan [B158]); DRAFT O-129 last

Lane b158ans, 2026-12-15. READ-ONLY research: no engine, no timing, no make check. The only computation is a nice'd
python pass over the committed `docs/dev/measurements/2026-12-09-b154read/partC_cells.tsv` (row counts and ratios) plus
reads of committed records' row counts. Every figure below is a committed number or labelled "recomputed here".

## Q1 -- cell grain

### 1.1 pcrec's reading of `reduce_set_cell` is CORRECT (with two additions)

- `pcrecbench/reduce.py:273-283` `cells_from_record` keys cells `(pattern_id, regime, form)`; `form` absent = `plain`.
  One record = one testee, so the full key is (sub-bench, testee, pattern, regime, form).
- `reduce.py:204-251` `reduce_set_cell`: per trial number COMMON to every subject, SUM the per-subject ns/call
  (`reduce.py:244`), then median/min/max/stddev over those per-trial sums (`:246-251`). So a cell is ONE pattern over
  all of its subjects, summed. Consequence pcrec should carry: heavy subjects dominate the sum. Measured: the same
  `grow-lb-alnum36` large pair reads x0.819 on the full lookflip@0.2 subject set and x1.044 on the 57 subjects shared
  with 0.1 (ledger 2026-12-15-b159-9d90cb691.md:117, :135) -- a cell's SIGN can depend on its subject mix.
- ADDITION 1: the whole cell is EXCLUDED (no number) if ANY of its subjects fails its expectation (`reduce.py:234-238`).
  A moved pattern with one gave-up/wrong subject drops out of any set-grain gate silently; the gate must COUNT those.
- ADDITION 2: `call-stream` rows are never set cells (`reduce.py:265`, `SET_GRAIN_SKIP_REGIMES`).
- There is NO multi-pattern reducer. A "cell that is a SET of patterns" (option b) is new code, not a flag.

### 1.2 Where x1.044 comes from -- NOT "the p95 over one-pattern cells" pooled

- The gate's text: b156 ledger section 2.0 (2026-12-13-b156-8ebbb8813.md:49): "the bench's measured same-program
  cross-window noise p95 (the floor, x1.044)". The floor is a CROSS-WINDOW (two records, here 15 days apart) null.
- The measurement behind it is b154 Part C (ledger 2026-12-09-b154-6a59f8296.md:331-344): 689 `pcrec-auto` cells,
  684 program-identical, d6c5e71a5 vs 6a59f8296, grouped per (set, regime), each group's p95 |d| 1.1-4.4 %
  (largest: litrun short 4.4 %, n=14, line 337). x1.044 is therefore the LARGEST per-(set,regime) p95, a max over
  groups of a per-group p95, with groups as small as n=1-14 -- not a pooled p95 over all cells. I did not find a
  primary derivation sentence in this repo (D206 addendum 4 is pcrec's text); this is a reconstruction from the
  ledger's own table: the 4.4 % matches to the digit. pcrec should confirm it with its own D206 text.
- Recomputed here from `partC_cells.tsv` (sig=pcrec-auto, ident=identical, 686 cells; filter differs from the
  ledger's 684 by two cells, so litrun short reads 5.05 % instead of 4.4 %): pooled p95 |d| 2.63 %; pooled
  p99 ratio x1.049; per-group p95 |d| 1.0 %-5.05 % (altwide large 3.97 %, capability large 3.80 %, syntax 2.1-2.4 %,
  bounded 1.7-2.3 %); 11/686 = 1.60 % of null cells exceed x1.044, 5/686 = 0.73 % also exceed the IQR clause of
  row 2 (`slower` in the tsv). The noisy ones: `trim-nested-star` large x1.601 (the multimodal cell), `lit-l8` short
  x1.062, `mod-unset` short x1.055, `ipv4-near-miss` large x1.053.
- The SAME-WINDOW twin null is far tighter: b156 360 cells in two records 40 min apart: median x1.0013, p95 |d|
  2.5 %, 1 cell over the floor (`cls-range` short x1.065) = 0.28 % (b156 ledger :67); b159 362 controls, 0 over
  (b159 ledger :53). So x1.044 is conservative for a twin arm run in one window and CORRECT as a floor for anything
  compared across windows.

### 1.3 Multiplicity across about 456 patterns

Cells = 456 patterns x (2-3 regimes) x forms = roughly 900-1,400 per arm pair. Expected null exceedances of the
floor ALONE: 0.28 % -> 3-4 (same window), 1.6 % -> 14-22 (cross-window). With row 2's IQR clause (0.73 %): about
7-10 cross-window. "Any SLOWER cell fails the gate" is therefore a gate that fails by chance on a null run.
b159 already shows the shape: 13 SLOWER among 64 moved cells, but those were real movers; the nulls in b156/b159
(360/362) sat at 0-1.

### 1.4 Recommendation: (b), with (a) kept only as a count read against the null -- and the A/A census is
required either way

- (a) per-pattern cells + "stratum/multiplicity treatment": there is no such treatment in the harness. The
  reporter has per-cell verdicts and the v1.4 trial-agreement rule is per (pattern, regime, form) group
  (`reduce.py:297-309`), nothing that budgets false positives over a population. Adopting (a) means building one:
  per stratum (set x regime, whose nulls differ 1.0-5 %) an allowed count from the A/A binomial upper bound.
- (b) a set-grain floor by construction needs an A/A census at that grain: same program, two records in one window.
  That census is also exactly what (a)'s count budget needs. So the A/A arm is not optional under either choice.
- (b) is the better primary because sampling noise of an aggregate shrinks (the per-(set,regime) GEOMETRIC MEAN of
  the null ratios, recomputed here, sits at x0.9989-x1.0087 for groups of n>=34; capability large 1.0087 is the
  widest) so a x1.02-1.03 aggregate floor can be MEASURED, and a loss of the target size is resolvable where
  per-pattern x1.044 cannot resolve it. Use the geometric mean of per-pattern ratios, never the sum of absolute ns (a
  sum is dominated by the few slowest patterns).
- What (b) hides: a x1.06 loss on 3 % of patterns vanishes in a mean. Hence "per-pattern guards for named risk
  classes", as pcrec proposed: the guard cells keep the strict row-2 rule (floor + IQR + disjoint), stated per class
  in advance, not a population test.
- Pre-declare, per stratum: the n of cells, the cells excluded for a failing subject (1.1 ADDITION 1), the cells
  whose lever and twin share `program_sha256_v3` (treated as controls, as b156/b159 did), and the rule when
  a record reads `inconclusive-spread` (re-run once, then counted).

## Q2 -- sizing

### 2.1 What the parameters are

- `--trials` (`__main__.py:411`, `run` default 5; `quick` default 3, `:506`): raw trials per
  (pattern, subject, regime). The pinned tier needs >=5 and odd or the record is `inconclusive-spread`/`n/a-trials`
  (`__main__.py:236-237`, :398-399).
- `--budget` (`quick`: `__main__.py:518-521`, default 2 s; `run` uses 20, `harness.py:77`
  `TRIAL_BUDGET_SECONDS`): a per-TRIAL calibration cap, not a wall-time limit. Each subject's loop targets
  `TARGET_LOOP_SECONDS = 0.050` (`harness.py:76`); `harness.py:592-600` computes `capped = int(budget / total)` with
  `total` = sum of the per-iteration seconds over the whole subject sweep of the regime, and cuts the loop count
  when the predicted sweep would exceed the budget (the record's calibration_note says when it bound). So
  `--budget` changes the iteration counts only on cells where one pass over all subjects is costly (large
  subjects), and a quick default of 2 s binds there where the pinned 20 s does not.
- The wall limit is the window script's: `CELL_CAP` (`scripts/run_window.sh:145`, default 5400 s) per cell.

### 2.2 Measured cost per pattern per arm (pinned, trials 5, budget 20, b154/b159 chain logs)

Source: `/var/tmp/pcrecbench/b154win/chain.log`, `/var/tmp/pcrecbench/b159win/chain.log` (CELL_DONE minutes include
compile, pre-flight retries, sidecars); pattern counts from the records.

| set | cell wall | patterns | min / pattern / arm | rows (5 trials) | ms / row |
|---|---|---|---|---|---|
| syntax@0.2 (b159, auto) | 43 min | 84 | 0.51 | 37,170 | 69 |
| utf8 (b159) | 36 min | -- | -- | -- | -- |
| capability@0.4 (b154, auto) | 63 min | 70 | 0.90 | 32,900 (2 regimes) | 115 |
| bounded@0.3 (b154, auto) | 48 min | 43 | 1.12 | 21,500 | 134 |
| lookflip@0.2 (b159, auto) | 16-21 min | 19 | 0.84-1.1 | -- | -- |

Range: 0.5-1.1 min per pattern per arm; heavier where the sets carry large subjects (capability, bounded).

### 2.3 The estimate for 456 patterns

456 x 0.5-1.1 = 3.8-8.4 h per arm; the Q1(b) design needs MOVED + TWIN + the A/A arm (a second TWIN) =
three arms = 11-25 h, i.e. 1-2.3 windows of the 20:00-07:00 shape (11 h). I do not know the moved population's set
composition; our own both-arms `program_sha256_v3` compare gives it per set in one compile-only pass (the b159prep
method), after which the estimate is a sum of per-set rows above. Overheads, measured at b159: 38 pre-flight refusals
over 20 cells at about 35 s per retry cycle (chain.log: `attempt N rc=3` lines 35 s apart) = about 22 min of a 6.9 h
window (5 %); an `inconclusive-spread` re-measures the cell once (doubles it; b159 had none). Plan 1.1x for refusals,
1.1x for one spread re-run per ten cells, and 7 h of dead cell-time per 11 h window ceiling is not safe -- assume
6.5-7 h of cells per window as b159 delivered.

### 2.4 Is one dry `quick` of one cell the right sizing run? NO, not as `quick` defaults stand.

- `quick` is the scratch tier with trials 3 and budget 2: it has no quiet gate, so none of the retry cycles above, and
  a binding 2 s budget cuts the loop counts on large-subject cells, so its ms/row is not the pinned run's.
- Better: a `run --tier scratch --trials 5 --budget 20` of one whole small set (loglines or litrun, about 9 min
  pinned, b154 chain.log) at the target pin gives ms/row at the pinned parameters; add the measured 5 % refusal
  overhead and the per-set table above for the large sets. It is scratch, so it needs the same pcrecdev1/Frank
  timing clearance as any run, and does not enter the canonical store. `--subjects K` (first K subjects of each
  regime's set) shortens it, but manifest order decides whether K subjects are the cheap ones, so it extrapolates
  worse than a whole small set.
- The per-pattern wall table above is the evidence base we already have; a dry run mainly checks it at the new pin
  (the DFA route for capture-only patterns changes the cost per row, which is the thing being gated).

## Q3 -- a near-floor positive control (x1.06-1.10)

Requirement: a loss of known size, in one variable, resolvable through the same chain (calibration, pre-flight,
trial-agreement, set-grain reduction, verdict). What I could find, ranked.

1. **Analysis-time injection (the power curve).** Take the real A/A and MOVED/TWIN records from the window and
   multiply the MOVED arm's per-trial sums by exact 1.06 / 1.08 / 1.10 before the verdict rule, per cell, over ALL cells.
   Exactly calibrated, free, and measured on the real per-cell noise and IQR, so it answers the question
   "at which loss does THIS cell resolve" for every one of the ~456 cells instead of one. What it does not test:
   that the measurement chain sees a real slowdown. Needs no new harness feature (reads records; the store load is the
   memory-heavy kind, so detached per the BOILERPLATE rule). Recommended as the PRIMARY control.
2. **A real physical arm, characterised in the same window.** Existing candidates, with their measured sizes
   (all single-variable deny flags already in the roster; none needs new code):
   - `pcrec-auto-noedge` (`-fno-scan-edge`) on loglines `iso-ts`: x1.089 search / x1.067 throughput at 1989c62 at the
     pinned tier, five trials, BD7 (ledger 2026-09-03-altwide-0.2-noedge-ccrerun-1989c62.md:712-726; it matched
     the cross-pin regression section 7.2 to three figures). BUT the same pair read x1.014 / x1.009 at fc719ca4
     (ledger 2026-10-02-b120-b121-fc719ca4.md:300-325) -- the effect is PIN-BOUND (and [SCANEDGE-SET] has since
     changed what the flag denies, abi 86). Not usable without re-measuring at the gate's pin.
   - `pcrec-auto-nolookdfa` (`-fno-long-lookaround-dfa`) on lookflip `grow-lb-alnum36` short: default/twin x1.095
     (b159) and x1.130 (b156) -- two windows, same artifacts (b159 ledger :129); but the cell is subject-mix
     sensitive (large x0.819 vs x1.044, section 1.1) and its size depends on lookaround behaviour that is the pcrec
     flip itself; a poor control for a different change.
   - `-O` level (b117 ledger, fc719ca4, budu box): population medians only (`-O1` auto x1.04-1.12, `-Os` DFA-only
     x1.25, `-O3` x1.0001) with per-cell spread from x0.67 to x3.4; not calibratable per cell, old box.
   - `-falign-functions=64` (`pcrec-auto-align64`): a ~6 % layout effect on one cell, with the hypothesis
     refuted (O-16); not a clean controlled loss.
   Verdict: iso-ts/noedge is the best existing physical arm IF re-characterised at the gate's pin (9 min of loglines
   x 2 arms), reported as "the control resolved a loss of the size measured the same window", not as a pre-set
   x1.08. If the re-characterisation reads under x1.044, the arm is dropped and the injection stands alone.
3. **A calibrated delay arm in the driver (multiplicative busy-wait).** Does not exist in the harness (searched
   `testees/*.c`, `*.py`, `pcrecbench/*.py`). A constant-ns delay gives a different ratio on every cell (1 + d/t);
   a MULTIPLICATIVE one (spin for f x the call's own elapsed time) needs a clock read inside the timed call, which on
   a 78 ns cell is a significant fraction of the thing measured. It would also touch the driver every arm shares.
   Not trusted until proven on the null.
4. **Subject padding.** Rejected: both arms read the same subjects, so padding raises both; it can make a loss only
   if one arm gets different subjects, which breaks the oracle expectations and the manifest.

Proposal: control 1 for the power claim over all cells, control 2 as the one physical positive cell, both stated
BEFORE the window; the -O2 vs -O0 gross control stays as the gross end of the range.

## O-129 (DRAFT) -- reply to I-187: grain, sizing and a near-floor control for the [ENG-TDFA] gate

**Q1 grain.** Your reading of `reduce_set_cell` is right (`reduce.py:204-251`, keyed `(pattern, regime, form)` per
testee; heavy subjects dominate the per-trial sum; a cell with ANY failing subject carries no number, so count those).
Two corrections to the floor: x1.044 is not a pooled p95 over one-pattern cells; it is the largest per-(set, regime)
p95 (4.4 %, litrun short, n=14) of b154 Part C's 684 program-identical cells, two records 15 days apart. Recomputed on
686 cells: pooled p95 |d| 2.6 %, 1.6 % of null cells exceed x1.044 (0.73 % with row 2's IQR clause), and the
same-window twin null is tighter (0.28 % b156, 0 of 362 b159). Over about 456 patterns x 2-3 regimes that is 4 (same
window) to 22 (cross-window) null exceedances: "any SLOWER cell fails" fails by chance. **We recommend (b)**: set-grain
cells as the geometric mean of per-pattern ratios per (set, regime), their floor measured by an A/A census in the same
window (a third arm, TWIN twice), plus per-pattern guards at the strict row-2 rule only for the named risk classes.
(a) needs its own A/A for the count budget anyway, and we have no multiplicity treatment to hand you.
**Q2 sizing.** `--budget` is a per-trial calibration cap (the pinned runs use 20; `quick` defaults 2), not a wall
limit; `--trials 5` is the pinned minimum for the spread rule. Measured on this box: 0.5-1.1 min per pattern per arm
(syntax 0.51, capability 0.90, bounded 1.12), so 456 patterns = 3.8-8.4 h per arm, 11-25 h for MOVED+TWIN+A/A, i.e. two
windows (b159 delivered 6.9 h of cells; pre-flight refusals cost 5 %). We will give the per-set figure once our
both-arms program-hash compare names the set composition. A default `quick` is NOT the right sizing run (trials 3,
budget 2, no gate); use a scratch-tier `run` of one whole small set at trials 5 / budget 20.
**Q3 control.** Primary: exact x1.06/1.08/1.10 injection into the MOVED arm's trial sums of the window's own records,
rule applied per cell (a power curve over every cell, zero cost). Physical: `pcrec-auto-noedge` on loglines `iso-ts`
(x1.089 search / x1.067 throughput at 1989c62, but x1.014 at fc719ca4: pin-bound), to be re-characterised at the
gate's pin in the same window; read as "resolved a loss of the size measured now". No delay-arm exists in the harness
and we would not trust one untested. Nothing needs running before your pin names the arms. REPLY: one line.
