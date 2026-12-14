"""docs/dev/measurements/probe_b159prep_bootharms.py -- [B159] (lane b159prep, 2026-12-14, inbox I-188):
the BOTH-ARMS lookaround population. Compile-only (no match run, no timing, no store/reports write).

Every pattern of every sub-bench under bench/ (not just those whose text shows a lookaround: the selection is the
program compare, the text flag `la_text` is a column so a mover with no lookaround syntax is visible), in both forms
(plain, whole-subject `(?:P)\\z` via record.whole_subject_text), compiled by TWO arms and compared by the v3 program
identity (tools/program_identity.py normalize_v3; v2 sha also shown):

  --mode lever   (default; the pins <= 8ebbb8813)
      TWIN  = the testee's own config (`pcrec`, flags F)           == pcrec-auto / -utf8 / (+ -fno-rev-end)
      MOVED = `pcrec-harness` + F + --harness=product            == pcrec-auto-lookprod / -utf8 / -norevend
      CONTROL (rows that differ only) = MOVED + -fno-long-lookaround-dfa  (must equal TWIN: b154's 96/96 reading)
  --mode flag    (the post-flip pin: --harness=product is RETIRED there)
      TWIN  = `pcrec` + F + -fno-long-lookaround-dfa  (the old default)
      MOVED = `pcrec` + F                              (the new default)

VARIANTS per set (the adapter configs the set calls for): base F = ["--features","all"] for every set; `norevend`
(+ -fno-rev-end) for lookflip; `utf8` (+ -e utf8, INSTEAD of base) for bench/utf8. (pcrec's own sweep did the same:
utf8 set under -e utf8, NOREVEND arm on lookflip.) Identity is read by v3 on ONE basename (a.c/a.h), as the b156 census.

    python3 docs/dev/measurements/probe_b159prep_bootharms.py OUT.tsv [JOBS] [PIN] [MODE]
    run from the repo root, under `nice -n 19`; PIN default 8ebbb8813 (build/pcrec-<PIN>/build in the MAIN checkout).
"""
import concurrent.futures as cf
import os, re, subprocess, sys, tempfile
sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.join(os.getcwd(), "tools"))
import program_identity as PI                          # noqa: E402
from pcrecbench import subbench as _sb                  # noqa: E402
from pcrecbench import record as _rec                   # noqa: E402
from pcrecbench import capability as _cap               # noqa: E402

OUT = sys.argv[1]
JOBS = int(sys.argv[2]) if len(sys.argv) > 2 else 2
PIN = sys.argv[3] if len(sys.argv) > 3 else "8ebbb8813"
MODE = sys.argv[4] if len(sys.argv) > 4 else "lever"
MAIN_BUILD = os.environ.get("B159_BUILD", "/home/pcrec/projects/pcrec-bench/build")
TMPROOT = "/var/tmp/pcrecbench/b159repin/tmp"
BASE = ["--features", "all"]
DENY = "-fno-long-lookaround-dfa"
LA = re.compile(rb"\(\?<?[=!]|\(\*(?:pla|plb|nla|nlb|positive_look|negative_look)", re.I)
WARN = re.compile(rb"large artifact: (\d+) bytes of emitted C source \((\d+) of code\)")
STAMP = re.compile(r'^#define (RX_[A-Z0-9_]+) (.*)$', re.M)


def variants(setname):
    if setname == "utf8":
        return [("utf8", BASE + ["-e", "utf8"])]
    v = [("base", BASE)]
    if setname == "lookflip":
        v.append(("norevend", BASE + ["-fno-rev-end"]))
    return v


def emit(comp, flags, pat, workdir):
    os.makedirs(workdir, exist_ok=True)
    out = os.path.join(workdir, "a.c")
    b = os.path.join(MAIN_BUILD, "pcrec-%s/build/%s" % (PIN, comp))
    try:
        r = subprocess.run(["nice", "-n", "19", "taskset", "-c", "0-5", b, "-p", "rx", "-fcomments",
                            "--warn-emit-bytes=1"] + flags + ["-o", out, "--pattern", bytes(pat)],
                           capture_output=True, env=PI.C_ENV, timeout=900)
    except subprocess.TimeoutExpired:
        return None, "-", "TIMEOUT"
    if r.returncode != 0:
        return None, "-", r.stderr.decode("utf-8", "replace").strip().split("\n")[-1][:140]
    ms = WARN.findall(r.stderr)
    sz = "%s:%s" % (ms[-1][0].decode(), ms[-1][1].decode()) if ms else "-"
    parts = []
    for p in (out, out[:-2] + ".h"):
        if os.path.exists(p):
            with open(p, "rb") as fh:
                parts.append(fh.read().decode("utf-8", "surrogateescape"))
    return PI.SEP.join(parts), sz, None


def arms(vflags):
    if MODE == "lever":
        return (("pcrec", vflags), ("pcrec-harness", vflags + ["--harness=product"]),
                ("pcrec-harness", vflags + ["--harness=product", DENY]))
    return (("pcrec", vflags + [DENY]), ("pcrec", vflags), None)


def one(job):
    setid, pname, vname, vflags, form, pat = job
    la = "LA" if LA.search(pat) else "-"
    tw, mv, ct = arms(vflags)
    with tempfile.TemporaryDirectory(dir=TMPROOT) as tmp:
        tt, tsz, terr = emit(tw[0], tw[1], pat, os.path.join(tmp, "t"))
        mt, msz, merr = emit(mv[0], mv[1], pat, os.path.join(tmp, "m"))
        ctl = "-"
        if tt is None and mt is None:
            cls, moved = "refused-both", ""
        elif tt is None or mt is None:
            cls, moved = "refusal-mover", "twin=%s moved=%s" % (terr or "ok", merr or "ok")
        else:
            st, sm = dict(STAMP.findall(tt)), dict(STAMP.findall(mt))
            moved = ";".join("%s:%s->%s" % (k, st.get(k), sm.get(k))
                             for k in sorted(set(st) | set(sm)) if st.get(k) != sm.get(k))
            v3 = PI.normalize_v3(tt) == PI.normalize_v3(mt)
            v2 = PI.program_sha256_of_text(tt) == PI.program_sha256_of_text(mt)
            cls = "same" if v3 else "DIFFERS"
            cls += "(v2-%s)" % ("same" if v2 else "differs")
            if not v3 and ct is not None:
                ctt, _, cerr = emit(ct[0], ct[1], pat, os.path.join(tmp, "c"))
                ctl = ("ctl-ERR:" + (cerr or "")) if ctt is None else (
                    "ctl==twin" if PI.normalize_v3(ctt) == PI.normalize_v3(tt) else "ctl!=twin")
    return [setid, pname, vname, form, la, cls, ctl, tsz, msz, moved]


def main():
    os.makedirs(TMPROOT, exist_ok=True)
    jobs = []
    for n in sorted(os.listdir("bench")):
        if not os.path.exists("bench/%s/subbench.toml" % n):
            continue
        sb = _sb.find(n)
        for p in sb.patterns:
            text = sb.pattern_bytes(p.name)
            fs = "free-spacing" in _cap.pattern_requires(p)
            for form, t in (("plain", text), ("whole", _rec.whole_subject_text(text, fs))):
                for vn, vf in variants(sb.id.split("@")[0] if "@" in sb.id else sb.id):
                    jobs.append((sb.id, p.name, vn, vf, form, t))
    print("jobs", len(jobs), "pin", PIN, "mode", MODE, file=sys.stderr, flush=True)
    rows = []
    with cf.ThreadPoolExecutor(JOBS) as ex:
        for i, r in enumerate(ex.map(one, jobs)):
            rows.append(r)
            if i % 50 == 0 or r[5].startswith(("DIFF", "refusal")):
                print(i, "\t".join(r[:7]), file=sys.stderr, flush=True)
    with open(OUT, "w") as fh:
        fh.write("#pin=%s mode=%s\n" % (PIN, MODE))
        fh.write("#set\tpattern\tvariant\tform\tla_text\tclass\tcontrol\temit_twin\temit_moved\tstamp_moves\n")
        for r in rows:
            fh.write("\t".join(r) + "\n")
    print("B159 PROBE DONE %d rows" % len(rows), file=sys.stderr)


if __name__ == "__main__":
    main()
