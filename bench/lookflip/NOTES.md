# bench/lookflip -- NOTES (lookflip@0.1)

ENGINE-NEUTRAL (R-BENCH-4). Every pattern is ordinary PCRE; nothing here
names an engine's mechanism, and no expectation depends on one. The set asks
one question of any engine: what does look-around cost when its answer
depends on bytes far from the candidate start (the end of the subject, or
R / 300 / 36 bytes back), and does a mechanism that wins on one shape lose
on the one that just misses?

## Patterns (15; ids stable, texts in `patterns/`)

| id | pattern | why the row exists |
|---|---|---|
| `end-lb-c-z` | `(?<=ab)c*\z` | look-behind then a c run pinned to the true end |
| `end-nlb-c-z` | `(?<!ab)c*\z` | its negation (matches nearly everywhere: an empty-tail match at the end) |
| `end-nlb-nl-c-dollar` | `(?<!b\n)c*$` | negative look-behind containing a newline, with `$` (before-final-newline) |
| `end-ab-lb-dollar` | `[ab]+(?<=ab)$` | a class run whose acceptance is decided at the END by a look-behind; failing endings backtrack over the whole run |
| `end-ab-nlb-dollar` | `[ab]+(?<!ab)$` | the negation of the above |
| `end-alt-z-lb` | `c$\|\Z\w(?<=\nb)$` | an alternation whose second arm is end-anchored by `\Z` with a look-behind; as written the second arm cannot match (`\Z` leaves no byte for `\w`), so only `c$` ever answers -- kept verbatim as the shape under test |
| `end-empty-alt-dash` | `-?(?:(?=)\|)$` | empty alternation (an empty look-ahead arm and an empty arm) before `$` |
| `end-empty-alt-w` | `\w{1,2}(?:(?=)\|)$` | the same tail after a short counted word |
| `reach-dense` | `(?<=(?s).{R})x`, R = 64 | a look-behind of reach R at EVERY start under find-all, dense hits. R is `looktext.REACH_R` (one line) |
| `grow-nlb-x300` | `(?<!x{300})c+` | counted negative look-behind, 300 |
| `grow-lb-a300` | `(?<=a{300})c+` | counted look-behind, 300 |
| `grow-lb-alnum36` | `(?<=abcdefghijklmnopqrstuvwxyz0123456789)!` | a 36-byte literal look-behind |
| `grow-lb-ab64` | `(?<=ab{64})b*` | a counted look-behind followed by a nullable repeat |
| `layered-k4` | `(?<=[a-z]{3})(?<!x[0-9])[a-z0-9]{2,6}(?=[a-z0-9]{4})(?![aeiou]{3})` | four assertions (two behind, two ahead) around a bounded body |
| `floor` | `#` | the set's floor: one literal byte |

## Subjects

SHORT (48, regime `search_short`, 6-900 B, `short_search_max_bytes = 1024`):
`end-*` (19: 400 B of prose + one of 19 endings -- ab, abccc, abccx, xb, ba,
ccc, bccc, ab+nl, b+nl, b+nl+ccc, nl+b, c, c+nl, -, --, ok, space, ., nl),
`abrun-*` (5: [ab]-only runs 254-898 B ending ab / ba / ab+nl, and an
alternating 512 B), `reach-*` (5: x at offset R-1 [no match], R [first
match], an embedded newline inside the R bytes, a dense 512 B, an early-x
512 B of near-misses), `grow-*` (14: 299/300/301 x runs and a runs before
`ccc`, the 36-byte literal / one byte short / last two swapped before `!`,
b-runs of 63/64/65), `layered-*` (6), `floor-hash-line` (1). Each family
carries real matches AND near-misses; m/n per pattern is in
`pattern_facts.tsv` (derived, never typed here).

THROUGHPUT (9, regime `throughput` = find-all; expectation = first span +
non-overlapping match count): three 256 KiB prose files whose last bytes
differ (`ab`, `b\n`, `x-`: long lines whose ending decides the end-anchored
members), two 1.5 KiB [ab] runs ending ab / ba (the failing arm of
`[ab]+(?<=ab)$` is quadratic; 1,536 B keeps n^2/2 ~ 1.2 M steps under
libpcre2's 10 M match limit, so the oracle answers rather than gives up),
`tp-reach-dense-1m` (no x for R bytes, then x on ~1 of 4 bytes, 261,692
matches), `tp-reach-sparse-256k` (256 matches), `tp-grow-256k` (a grower
motif every ~2 KiB, satisfied and just missed), `tp-layered-256k`
(identifier-ish tokens). 2,624,512 B total. All 855 (pattern, subject,
regime) expectations come from the libpcre2 oracle; no oracle give-ups.

Every pattern is run over every subject (nothing is filtered by applicability):
most (pattern, subject) cells are near-miss/no-match by design, which is the
point of a failing-scan set.

## Declared facts
- Oracle refusals: none. The oracle compiled all 15 and answered all 855.
- Regimes: `search_short` + `throughput`; no `match` regime (a line is not a
  candidate to validate whole).
- `end-alt-z-lb` never matches on a throughput subject (see its row).
- Cell time (estimate, nothing timed here): see
  docs/dev/lanes/b154set_report.md.
