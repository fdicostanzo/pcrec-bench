"""docs/dev/measurements/probe_b154prep_census.py -- [B154] (lane b154prep,
2026-12-08, inbox I-181): STEP 2 of the compile-only census for the re-pin
d6c5e71a5 (abi 112) -> 6a59f8296 (abi 114). Reads the raw emits
probe_b154prep_emit.py wrote and classifies every row.

Per row (set, pattern, pcrec flag SIGNATURE, form): refusal verdict; program
identity v2 and v3 (tools/program_identity.py); pcrec's own emit_bytes:code
at both pins; every RX_* stamp whose value moved (RX_ABI aside); and an
ATTRIBUTION by abi step, from markers VERIFIED in the text:

  abi114-nevermatch   K178: new RX_DFA_SCAN "empty" where the old was not
                      (the never-match proof's run walk -> the empty engine)
  abi113-k175         cannot fire here: K175 moves only `.rxt` compiles and
                      every census emit is `--pattern` (listed for the record)
and THREE NON-ABI EVENTS pcrec's abi changelog does not list (each landed
between the pins with no abi bump; found by this census, read from pcrec's
own merge log, read-only):
  k177-decline-dfa-size  a REFUSAL MOVER: the old pin refused "pattern too
                      large: N bytes of emitted C source", the new one ships
                      the VM with RX_ENGINE_WHY "dfa over the emitted-size
                      cap: N bytes" (pcrec 37f47e4aa, K177, the fit_rungs
                      row `decline-dfa-size`; the same N both sides)
  k179-nfa-cap-decline   a refusal mover whose old error names the NFA state
                      cap and whose new artifact is the VM (pcrec 23b104038)
  reqla-l2            [REQ-LOOKAROUND] L2 (pcrec 9bbe34428): an RX_REQ_*
                      stamp moved on a pattern with a positive lookahead --
                      the required run now reaches into the lookahead
                      (`item(?= done)`: `item` -> `item done`)
  stamp-only          a stamp moved with v3 identical (named in stamp_moves;
                      also attributed when a marker above fits)
A v3-changed row with no marker is UNATTRIBUTED (its changed chunks printed).

THE LEVER ARMS (new pin, pcrec-harness): `lever` (--harness=product) against
the new default -- a MOVER when the program differs (v3), with the two
RX_ENGINE / RX_DFA_SCAN / RX_ENGINE_SEL values; `leverdeny` (+
-fno-long-lookaround-dfa) against the new default BYTE FOR BYTE (I-181's
control: "default pcrec == pcrec-harness --harness=product
-fno-long-lookaround-dfa"); `levernorevend` (+ -fno-rev-end) recorded.

THE CELL LIST (I-181 PART C): each signature stands for every pinned testee
whose pcrec argv it is (signatures.tsv); a (set, testee) cell is CHANGED when
at least one of its rows is (v3 OR v2 program, OR a stamp, OR a refusal
verdict). Written to OUT_CELLS.tsv with changed/total per cell.

THE CLOSED-SET SWEEP: every RX_* value seen at 6a59f8296 (default AND lever
arms) that was never seen at d6c5e71a5, per macro -- each is a candidate for
a METADATA_DECL widening, read by hand in the lane report.

    python3 docs/dev/measurements/probe_b154prep_census.py EMITDIR OUT.tsv OUT_CELLS.tsv
"""
import collections, gzip, os, re, sys
sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.join(os.getcwd(), "tools"))
import program_identity as PI                          # noqa: E402
from pcrecbench import subbench as _sb                  # noqa: E402

_TEXT = {}


def look(sid, pid):
    if not _TEXT:
        import selfcheck as _sc
        for name, _p in _sc.subbench_dirs():
            sb = _sb.find(name)
            _TEXT[sb.id] = {p.name: bytes(sb.pattern_bytes(p.name)) for p in sb.patterns}
    t = _TEXT[sid].get(pid, b"")
    return "yes" if any(k.encode() in t for k in LOOK) else "no"

EMITDIR, OUT, OUT_CELLS = sys.argv[1], sys.argv[2], sys.argv[3]
ANY_STAMP = re.compile(r'^#define (RX_[A-Z0-9_]+) (.*)$', re.M)
LOOK = ("(?=", "(?!", "(?<=", "(?<!", "(?*", "(*pla:", "(*plb:", "(*nla:", "(*nlb:",
        "(*positive_look", "(*negative_look", "(*napla:", "(*naplb:", "(*non_atomic")


def read(key, tag):
    p = os.path.join(EMITDIR, "%s.%s.gz" % (key, tag))
    if not os.path.exists(p):
        return None
    with gzip.open(p, "rt", errors="surrogateescape") as fh:
        return fh.read()


def stamps(t):
    return dict(ANY_STAMP.findall(t or ""))


def moved(a, b):
    mv = [k for k in sorted(a) if k in b and a[k] != b[k] and k != "RX_ABI"]
    mv += ["-" + k for k in sorted(a) if k not in b]
    mv += ["+" + k for k in sorted(b) if k not in a]
    return mv


def chunk_names(old, new):
    a = {c[0][:90]: "\n".join(c) for c in PI._v3_chunks(PI.normalize_v3(old).rstrip("\n").split("\n"))}
    b = {c[0][:90]: "\n".join(c) for c in PI._v3_chunks(PI.normalize_v3(new).rstrip("\n").split("\n"))}
    ch = sorted(k for k in set(a) | set(b) if a.get(k) != b.get(k))
    names = []
    for k in ch:
        m = re.search(r"\b(rx_?\w*)\(", k) or re.search(r"\b(rx_\w+)", k)
        names.append(m.group(1) if m else k[:30])
    return sorted(set(names))


def v3eq(a, b):
    return PI.normalize_v3(a) == PI.normalize_v3(b)


POSLA = ("(?=", "(*pla:", "(*positive_lookahead:")


def reqla(sid, pid, so, sn):
    look(sid, pid)
    text = _TEXT[sid].get(pid, b"")
    moved_req = any(so.get(k) != sn.get(k) for k in ("RX_REQ_RUN", "RX_REQ_WHY", "RX_REQ_HANDOFF"))
    return moved_req and any(k.encode() in text for k in POSLA)


def refusal_attr(key, new, sn):
    if new is None:
        return "UNATTRIBUTED-refusal(new-refused)"
    p = os.path.join(EMITDIR, "%s.old.err" % key)
    err = open(p, errors="replace").read() if os.path.exists(p) else ""
    why = sn.get("RX_ENGINE_WHY", "")
    if sn.get("RX_ENGINE") == '"vm"' and "emitted C source" in err and "emitted-size cap" in why:
        return "k177-decline-dfa-size"
    if sn.get("RX_ENGINE") == '"vm"' and re.search(r"nfa|NFA", err) and "state" in err:
        return "k179-nfa-cap-decline"
    return "UNATTRIBUTED-refusal"


def size(field, tag):
    for part in field.split(";"):
        k, _, v = part.partition("=")
        if k == tag:
            return v
    return "-"


def main():
    sigs = {}
    for ln in open(os.path.join(EMITDIR, "signatures.tsv")):
        n, enc, flags, tids = ln.rstrip("\n").split("\t")
        sigs[n] = (enc, flags, tids.split(","))
    rows = [l.rstrip("\n").split("\t") for l in open(os.path.join(EMITDIR, "index.tsv"))][1:]
    out, seen_old, seen_new = [], collections.defaultdict(set), collections.defaultdict(set)
    seen_new_where = {}
    for r in rows:
        sid, pid, sig, form, key, sizes = r
        old, new = read(key, "old"), read(key, "new")
        so, sn = stamps(old), stamps(new)
        for k, v in so.items():
            seen_old[k].add(v)
        for tag in ("new", "arm_lever", "arm_leverdeny", "arm_levernorevend"):
            t = new if tag == "new" else read(key, tag)
            for k, v in stamps(t).items():
                seen_new[k].add(v)
                seen_new_where.setdefault((k, v), "%s %s %s %s %s" % (sid, pid, sig, form, tag))
        if old is None and new is None:
            v2 = v3 = "refused-both"
        elif old is None or new is None:
            v2 = v3 = "refusal-mover:" + ("old-refused" if old is None else "new-refused")
        else:
            v2 = "identical" if PI.program_sha256_of_text(old) == PI.program_sha256_of_text(new) else "changed"
            v3 = "identical" if v3eq(old, new) else "changed"
        mv = moved(so, sn) if old is not None and new is not None else []
        attr, names = "-", "-"
        if v3 == "changed" or v2 == "changed":
            ms = []
            if sn.get("RX_DFA_SCAN") == '"empty"' and so.get("RX_DFA_SCAN") != '"empty"':
                ms.append("abi114-nevermatch")
            if reqla(sid, pid, so, sn):
                ms.append("reqla-l2")
            attr = "+".join(ms) if ms else "UNATTRIBUTED"
            names = ";".join(chunk_names(old, new))[:240]
        elif v3.startswith("refusal-mover"):
            attr = refusal_attr(key, new, sn)
        elif mv:
            attr = "stamp-only" + ("+reqla-l2" if reqla(sid, pid, so, sn) else "")
        changed = (v3 != "identical" and v3 != "refused-both") or v2 == "changed" or bool(mv)
        # the lever arms
        lev, levd, levn = read(key, "arm_lever"), read(key, "arm_leverdeny"), read(key, "arm_levernorevend")
        has = "arm_lever=" in sizes
        sl = stamps(lev)
        if not has:
            lv = ld = ln_ = "-"
        else:
            if new is None and lev is None:
                lv = "refused-both"
            elif new is None or lev is None:
                lv = "refusal-mover:" + ("default-refused" if new is None else "lever-refused")
            else:
                lv = "same" if v3eq(new, lev) else "MOVED"
            if new is None and levd is None:
                ld = "refused-both"
            elif new is None or levd is None:
                ld = "DIFFERS-refusal"
            else:
                ld = "byte-identical" if new == levd else "DIFFERS"
            ln_ = "-" if "arm_levernorevend=" not in sizes else (
                "refused" if levn is None else ("same-as-lever" if lev is not None and v3eq(levn, lev) else "differs"))
        out.append(dict(set=sid, pattern_id=pid, sig=sig, form=form, lookaround=look(sid, pid), v2=v2, v3=v3,
                        changed="yes" if changed else "no", attribution=attr,
                        v3_changed_chunks=names, stamp_moves=",".join(mv)[:400],
                        old_bytes=size(sizes, "old"), new_bytes=size(sizes, "new"),
                        old_engine=so.get("RX_ENGINE", "-"), new_engine=sn.get("RX_ENGINE", "-"),
                        old_dfa_scan=so.get("RX_DFA_SCAN", "-"), new_dfa_scan=sn.get("RX_DFA_SCAN", "-"),
                        new_engine_sel=sn.get("RX_ENGINE_SEL", "-"),
                        lever=lv, lever_engine=sl.get("RX_ENGINE", "-"),
                        lever_dfa_scan=sl.get("RX_DFA_SCAN", "-"),
                        lever_engine_sel=sl.get("RX_ENGINE_SEL", "-"),
                        lever_bytes=size(sizes, "arm_lever"),
                        leverdeny=ld, levernorevend=ln_))
    cols = list(out[0].keys())
    with open(OUT, "w") as fh:
        fh.write("# probe_b154prep_census.py: d6c5e71a5 -> 6a59f8296, %d rows (one per set x pattern x "
                 "pcrec flag signature x form)\n" % len(out))
        fh.write("\t".join(cols) + "\n")
        for r in out:
            fh.write("\t".join(r[c] for c in cols) + "\n")
    # the (set, testee) cells
    cells = collections.defaultdict(lambda: [0, 0, set()])
    for r in out:
        for tid in sigs[r["sig"]][2]:
            c = cells[(r["set"], tid)]
            c[1] += 1
            if r["changed"] == "yes":
                c[0] += 1
                c[2].add(r["attribution"])
    with open(OUT_CELLS, "w") as fh:
        fh.write("# probe_b154prep_census.py: (set, testee) cells d6c5e71a5 -> 6a59f8296; changed = at least "
                 "one row whose v2/v3 program, a stamp or the refusal verdict moved\n")
        fh.write("set\ttestee\tsignature\tchanged_rows\ttotal_rows\tcell_changed\tattributions\n")
        sig_of = {t: n for n, (_e, _f, ts) in sigs.items() for t in ts}
        for (s, t), (ch, tot, at) in sorted(cells.items()):
            fh.write("%s\t%s\t%s\t%d\t%d\t%s\t%s\n" % (s, t, sig_of[t], ch, tot, "yes" if ch else "no",
                                                         ",".join(sorted(at)) or "-"))
    # summary to stdout
    C = collections.Counter
    print("rows=%d" % len(out))
    print("v3:", dict(C(r["v3"] for r in out)))
    print("v2:", dict(C(r["v2"] for r in out)))
    print("changed rows:", sum(r["changed"] == "yes" for r in out))
    print("attribution (changed rows):", dict(C(r["attribution"] for r in out if r["changed"] == "yes")))
    print("stamp moves:", dict(C(m for r in out if r["changed"] == "yes" for m in r["stamp_moves"].split(",") if m)))
    ncell = sum(1 for v in cells.values() if v[0])
    print("cells: %d of %d changed" % (ncell, len(cells)))
    print("lever:", dict(C(r["lever"] for r in out if r["lever"] != "-")))
    print("leverdeny vs default:", dict(C(r["leverdeny"] for r in out if r["leverdeny"] != "-")))
    lk = [r for r in out if r["leverdeny"] != "-" and r["lookaround"] == "yes"]
    print("leverdeny vs default, LOOKAROUND patterns only:", dict(C(r["leverdeny"] for r in lk)))
    print("lever, LOOKAROUND patterns only:", dict(C(r["lever"] for r in lk)))
    print("lever, lookaround-FREE patterns:", dict(C(r["lever"] for r in out if r["lever"] != "-" and r["lookaround"] == "no")))
    print("levernorevend:", dict(C(r["levernorevend"] for r in out if r["levernorevend"] != "-")))
    print("CLOSED-SET SWEEP (values at 6a59f8296 never seen at d6c5e71a5):")
    for k in sorted(seen_new):
        for v in sorted(seen_new[k] - seen_old.get(k, set())):
            if len(v) > 60 or re.fullmatch(r'"?-?\d+(ULL|u)?"?|0x[0-9a-f]+u?', v):
                continue
            print("  %s %s  (first: %s)" % (k, v, seen_new_where[(k, v)]))


if __name__ == "__main__":
    main()
