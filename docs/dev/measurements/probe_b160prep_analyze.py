"""docs/dev/measurements/probe_b160prep_analyze.py -- [B160] (lane b160prep, 2026-12-16, inbox I-192):
reads the long TSV written by probe_b160prep_census.py and prints the mover tables.

    python3 docs/dev/measurements/probe_b160prep_analyze.py census.tsv [--list ARM REF N]

A CELL is (set, pattern, form, config). Against a reference arm REF, a cell with arm A is
  refusal-mover   outcome differs (ok vs refused, or a different refusal text)
  route-mover     the engine/engine_sel stamp differs
  scan-mover      any scan-choice stamp (req_byte, req_run, req_why, req_handoff, dfa_prefilter(+offsets),
                  vm_prefilter, vm_start_scan) or the memchr literal set differs
  prog-beyond     `resid` differs: the program text differs BEYOND the scan literals/stamps
  other-moved     `other` differs: some non-scan, non-findings stamp differs (size/machine stamps)
  byte-value-only a scan-mover with NO scan-STRUCTURE stamp moved (req_why, req_handoff presence, dfa_prefilter,
                  vm_prefilter, vm_start_scan identical): only a byte / run / offset / memchr literal VALUE moved
  structural      a scan-STRUCTURE stamp moved (a pre-check emitted or dropped, a prefilter kind/start scan changed)
A mover is any of the first three or prog-beyond/other-moved. A mover "named" under prog-beyond is attributed to the scan
structure when a structure stamp moved; "UNEXPLAINED" when resid/other moved with NO scan stamp moving.
"""
import collections, csv, re, sys

path = sys.argv[1]
rows = []
with open(path) as f:
    first = f.readline()
    rd = csv.DictReader(f, delimiter="\t")
    rows = list(rd)
ARMS = ["none", "u8t0", "u8g2s2", "u8g2s10", "u8g2s30", "u8g2s50", "u8t1s10"]
cells = collections.defaultdict(dict)
for r in rows:
    cells[(r["set"], r["pattern"], r["form"], r["config"])][r["arm"]] = r
SCAN = ["req_byte", "req_run", "req_why", "req_handoff", "dfa_prefilter", "dfa_prefilter_offsets", "vm_prefilter",
        "vm_start_scan", "memchr"]
STRUCT = ["req_why", "dfa_prefilter", "vm_prefilter", "vm_start_scan"]


def kind(a, b):
    """classes (a set) of the difference of cell-arm a against reference b."""
    out = set()
    mask = lambda t: re.sub(r"\d+", "#", t)    # a refusal quotes a byte count that follows the FINDINGS stamp text length
    if a["outcome"] != b["outcome"] or (a["outcome"] == "refused" and mask(a["refusal"]) != mask(b["refusal"])):
        out.add("refusal-mover")
        return out
    if a["outcome"] == "refused":
        return out
    if a["engine/sel"] != b["engine/sel"]:
        out.add("route-mover")
    sm = [k for k in SCAN if a[k] != b[k]]
    hm = (a["req_handoff"] == "none") != (b["req_handoff"] == "none")
    if sm:
        out.add("scan-mover")
    if a["resid"] != b["resid"]:
        out.add("prog-beyond")
    if a["other"] != b["other"]:
        out.add("other-moved")
    if sm:
        # STRUCTURAL = a scan-structure stamp (req_why, prefilter kind, vm_start_scan, handoff presence) moved;
        # otherwise only a byte / run / offset / literal VALUE moved (the emitted code follows the literal)
        out.add("structural" if (any(a[k] != b[k] for k in STRUCT) or hm) else "byte-value-only")
    if ("prog-beyond" in out or "other-moved" in out) and not sm and "route-mover" not in out:
        out.add("UNEXPLAINED")
    return out


def moved(a, b):
    return bool(kind(a, b))


def vs(ref, arms, label, cfgs=None):
    print("\n== %s: arm vs reference %s ==" % (label, ref))
    for cfg in cfgs or sorted({k[3] for k in cells}):
        tot = sum(1 for c in cells if c[3] == cfg and "none" in cells[c] and cells[c].get(ref, {}).get("outcome") == "ok")
        print("-- config %s (cells compiled under the reference: %d)" % (cfg, tot))
        for arm in arms:
            cnt = collections.Counter()
            n = 0
            for c, d in cells.items():
                if c[3] != cfg or ref not in d or arm not in d:
                    continue
                k = kind(d[arm], d[ref])
                if k:
                    n += 1
                for x in k:
                    cnt[x] += 1
            print("   %-8s movers %5d  %s" % (arm, n, "  ".join("%s=%d" % kv for kv in sorted(cnt.items()))))


def moverset(arm, ref, cfg):
    return {c for c, d in cells.items() if c[3] == cfg and arm in d and ref in d and moved(d[arm], d[ref])}


if len(sys.argv) > 2 and sys.argv[2] == "--list":
    arm, ref, n = sys.argv[3], sys.argv[4], int(sys.argv[5])
    i = 0
    for c, d in sorted(cells.items()):
        if arm in d and ref in d:
            k = kind(d[arm], d[ref])
            if k:
                a, b = d[arm], d[ref]
                print(c, sorted(k), "|", "; ".join("%s %s->%s" % (x, b[x], a[x]) for x in SCAN if a[x] != b[x]))
                i += 1
                if i >= n:
                    break
    sys.exit()

print(first.strip())
print("cells:", len(cells), " rows:", len(rows))
oc = collections.Counter((r["config"], r["arm"], r["outcome"]) for r in rows)
print("outcomes (config, arm, outcome):", dict(sorted(oc.items())))
vs("none", ARMS[1:], "each table vs NO analysis")
vs("u8t0", ["u8g2s2", "u8g2s10", "u8g2s30", "u8g2s50", "u8t1s10"], "each u8g/t1 table vs u8t0 (UTF-8 mass alone)")

print("\n== per-share mover sets vs s30's (against none): equal / only-in-share / only-in-s30 ==")
for cfg in sorted({k[3] for k in cells}):
    s30 = moverset("u8g2s30", "none", cfg)
    for arm in ["u8t0", "u8g2s2", "u8g2s10", "u8g2s50", "u8t1s10"]:
        m = moverset(arm, "none", cfg)
        print("  %-7s %-8s |share|=%5d |s30|=%5d  equal=%s  only-share=%d only-s30=%d" %
              (cfg, arm, len(m), len(s30), m == s30, len(m - s30), len(s30 - m)))
print("\n== mover-set equality, pairwise among the four u8g* + t1 (against u8t0), per config ==")
for cfg in sorted({k[3] for k in cells}):
    sets = {a: moverset(a, "u8t0", cfg) for a in ["u8g2s2", "u8g2s10", "u8g2s30", "u8g2s50", "u8t1s10"]}
    print("  %-7s %s" % (cfg, "  ".join("%s=%d" % (a, len(s)) for a, s in sets.items())),
          " s2==s10==s30==s50:", len({frozenset(sets[a]) for a in ["u8g2s2", "u8g2s10", "u8g2s30", "u8g2s50"]}) == 1)

print("\n== s30 vs none movers by sub-bench (config auto) ==")
bys = collections.Counter(); tot = collections.Counter()
for c, d in cells.items():
    if c[3] != "auto" or "none" not in d or d["none"]["outcome"] != "ok":
        continue
    tot[c[0]] += 1
    if moved(d["u8g2s30"], d["none"]):
        bys[c[0]] += 1
for s in sorted(tot):
    print("  %-16s %4d of %4d compiled cells move under s30" % (s, bys[s], tot[s]))

print("\n== UNEXPLAINED (program/stamps beyond the scan choice moved with no scan stamp moving), s30 vs none ==")
n = 0
for c, d in sorted(cells.items()):
    if "none" in d and "u8g2s30" in d:
        k = kind(d["u8g2s30"], d["none"])
        if "UNEXPLAINED" in k or "route-mover" in k or "refusal-mover" in k:
            n += 1
            if n <= 40:
                print("  ", c, sorted(k))
print("   total:", n)
