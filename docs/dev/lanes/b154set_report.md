# b154set report -- bench/lookflip@0.1 (lane b154set, plan [B154], I-181 Part A items 2-5)

Nothing timed except two 1-trial/1-iter scratch smokes (nice 19, taskset 0-5, scratch store under
/var/tmp/pcrecbench/b154set/). Branch lane/b154set, worktree worktrees/b154set.

## Pattern table (15; texts in bench/lookflip/patterns/, m/n = matching subjects, from pattern_facts.tsv)

| id | pattern | short m/48 | tput m/9 |
|---|---|---|---|
| end-lb-c-z | `(?<=ab)c*\z` | 4 | 2 |
| end-nlb-c-z | `(?<!ab)c*\z` | 46 | 7 |
| end-nlb-nl-c-dollar | `(?<!b\n)c*$` | 48 | 9 |
| end-ab-lb-dollar | `[ab]+(?<=ab)$` | 4 | 2 |
| end-ab-nlb-dollar | `[ab]+(?<!ab)$` | 8 | 3 |
| end-alt-z-lb | `c$\|\Z\w(?<=\nb)$` | 8 | 0 |
| end-empty-alt-dash | `-?(?:(?=)\|)$` | 48 | 9 |
| end-empty-alt-w | `\w{1,2}(?:(?=)\|)$` | 43 | 8 |
| reach-dense | `(?<=(?s).{64})x` | 28 | 7 |
| grow-nlb-x300 | `(?<!x{300})c+` | 40 | 7 |
| grow-lb-a300 | `(?<=a{300})c+` | 2 | 1 |
| grow-lb-alnum36 | `(?<=abcdefghijklmnopqrstuvwxyz0123456789)!` | 1 | 1 |
| grow-lb-ab64 | `(?<=ab{64})b*` | 3 | 1 |
| layered-k4 | `(?<=[a-z]{3})(?<!x[0-9])[a-z0-9]{2,6}(?=[a-z0-9]{4})(?![aeiou]{3})` | 25 | 6 |
| floor | `#` | 1 | 0 |

## Subject table

| family | n | sizes | regime |
|---|---|---|---|
| end | 19 | 400-405 B | search_short |
| abrun | 5 | 256-900 B | search_short |
| reach | 5 | 80-512 B | search_short |
| grow | 12 | 40-370 B | search_short |
| layered | 6 | 6-600 B | search_short |
| floor | 1 | 32 B | search_short |
| tp-prose-end-ab-256k | 1 | 262144 B | throughput |
| tp-prose-end-bnl-256k | 1 | 262144 B | throughput |
| tp-prose-end-dash-256k | 1 | 262144 B | throughput |
| tp-abrun-ab-1536 | 1 | 1536 B | throughput |
| tp-abrun-ba-1536 | 1 | 1536 B | throughput |
| tp-reach-dense-1m | 1 | 1048576 B | throughput |
| tp-reach-sparse-256k | 1 | 262144 B | throughput |
| tp-grow-256k | 1 | 262144 B | throughput |
| tp-layered-256k | 1 | 262144 B | throughput |

Throughput total 2,624,512 B (litrun: 1.73 MB). Full per-subject ids/sha256/descriptions: manifest.tsv,
manifest_throughput.tsv.

## Cell-time estimate (state: ESTIMATE, nothing here is a measured cell)

Reference: litrun@0.1 pcrec-auto is 14 min per cell on this box (b152win_chain.sh header, "litrun@0.1
pcrec-auto [14]"; store/index.tsv carries no durations). Scratch smoke, same flags (trials 1, iters 1,
nice 19 taskset 0-5, same minute): litrun pcrec-auto 15.3 s / pcre2-jit 10.8 s; lookflip pcrec-auto
16.2 s / pcre2-jit 11.3 s, i.e. ratio 1.05-1.06 for 855 vs 1,134 (pattern,subject,regime) triples and
2.62 vs 1.73 MB. Scaling litrun's 14 min by that ratio gives ~15 min (pcrec-auto); the range 12-20 min
allows for the 5-trial iteration calibration on the 1 MiB dense subject and the 1.5 KiB quadratic [ab]
subjects, which a 1-iter smoke cannot see. Inside the requested 10-20 min; the first real cell
is the measurement.

## Oracle method

libpcre2 10.46 (2025-08-27) through pcrecbench/expectations.py, method `libpcre2-differential` (the
shared derivation, as every set). search_short: unanchored at offset 0; throughput: first span + non-
overlapping count (find-all). 855 rows = 15 x (48 + 9), re-derived by `gen_expectations.py --check`.
Oracle refusals / give-ups: none (the [ab] quadratic subjects were sized to 1,536 B to stay under the
10 M match limit; the oracle answered every triple). No second method needed.

## Scratch smoke result

`python3 -m pcrecbench run --subbench lookflip --testee {pcrec-auto,pcre2-jit} --tier scratch --trials 1
--iters 1 --force-unquiet --machine-id ryzen7700x` (needed --machine-id: the scratch store had no
machines.tsv): 855/855 match rows `matched-as-expected` on both; 15/15 patterns compile (pcrec: 30
compile rows = two forms). Status `inconclusive-load` (expected: force-unquiet, 1 trial). pcrec pin in
use was the adapter's current one (record shows testee id pcrec_d6c5e71a5_auto-caps-simdna).
The oracle-agreement of both testees is the 855/855 count above.

Other checks run: `gen_patterns/gen_expectations/gen_pattern_facts --check` pass;
`tools/export_rxt.py lookflip --verify` round-trip OK (15 rows vs --list-source); export regenerates
byte-identically.

## Charter-vs-committed checklist

| promise | where |
|---|---|
| 8 rev-end movers verbatim | patterns end-* (texts exact) |
| dense find-all `(?<=(?s).{64})x`, R a one-line parameter | `reach-dense`, `looktext.REACH_R`; tp-reach-dense-1m 261,692 matches |
| 4 growers verbatim | grow-nlb-x300, grow-lb-a300, grow-lb-alnum36, grow-lb-ab64 |
| layered k=4 | layered-k4 |
| floor per convention | floor `#` (one match on `floor-hash-line`) |
| regimes search_short AND throughput | subbench.toml |
| near-misses AND real matches per family | NOTES.md Subjects; m/n above |
| generic gates pass for bench/*/ | files in the litrun shape (sidecar, generators, manifests, expectations, pattern_facts, export); generators re-derive; the full `make check-harness` is OWED to the manager (> 4 min, hours of other checks) |
| engine-neutral NOTES | NOTES.md names no engine mechanism |
| NOTES/CLAUDE.md, bench/CLAUDE.md row | committed |
| oracle refusals declared | none to declare (stated in NOTES.md) |
| cell-time estimate stated | above, ~15 min |

## OWED
- `make check-harness` over the whole tree incl. lookflip (manager; no slice runner exists -- note
  `python3 tools/selfcheck.py --help` runs the whole suite, not a help text).
- Confirmation of the largest admitted R from b154prep: change `REACH_R`, re-run the five generators
  + export_rxt (subjects' offsets follow R).
- Not added to Makefile FRONT_OTHER / frontpage / trend: unmeasured.

## Caveats
- `end-nlb-c-z`, `end-empty-alt-dash` and similar match (empty) at the end of almost every subject, so
  they mostly read cost, not a flip; that is the shape asked for.
- `end-alt-z-lb`'s second arm is unreachable as written (kept verbatim; NOTES.md says so).
