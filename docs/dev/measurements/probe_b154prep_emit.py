"""docs/dev/measurements/probe_b154prep_emit.py -- [B154] (lane b154prep,
2026-12-08, inbox I-181): STEP 1 of the compile-only census for the re-pin
d6c5e71a5 (abi 112) -> 6a59f8296 (abi 114).

Population: every bench pattern (every sub-bench under bench/ by
ENUMERATION) x {plain, whole-subject} x every DISTINCT pcrec flag signature
of the pinned roster (adapter.config(tid)["flags"]; the emitted C depends on
pcrec's argv only -- cc, cflags and the `-in` buffer axis never reach pcrec,
so 58 pinned configs are 36 signatures). Byte signatures run on the byte
sets, `-e utf8` signatures on bench/utf8 (the roster's own split). Each row
is emitted at BOTH pins with the adapter's own argv shape
(`-p rx -fcomments --warn-emit-bytes=1 FLAGS -o OUT --pattern P`).

LEVER ARMS (new pin only, U3's test lever, pcrec checkers.md "The bench"):
on the signatures `-` (pcrec-auto) and `-e utf8` (pcrec-auto-utf8), plus
`--no-captures`, the pin build's `pcrec-harness` with `--harness=product`
(arm `lever`), the same with `-fno-long-lookaround-dfa` (arm `leverdeny`,
I-181's claim: == the default `pcrec` byte for byte), and on `-` the lever
with `-fno-rev-end` (arm `levernorevend`).

LEVER SCOPE: the lever touches lookarounds only, so the arms run on every
pattern of the sets the lookprod testees are chartered for (syntax, utf8)
and on every LOOKAROUND-bearing pattern (`(?=`, `(?!`, `(?<=`, `(?<!`) of
every other set -- not on altwide/bounded's lookaround-free wide rungs,
whose auto compiles are the census's cost (10-40 s each).

ORDER + RESUME: sets run cheapest first (altwide last), and rows already in
OUTDIR/index.tsv are kept and skipped (the first run was stopped once to
apply the two changes above; nothing it wrote is discarded).

Compile-only, no gcc, no timing; every output file is written under the
same basename (a.c/a.h) so a byte compare is meaningful. Step 2
(probe_b154prep_census.py) reads OUTDIR.

    B154_JOBS=2 python3 docs/dev/measurements/probe_b154prep_emit.py OUTDIR
"""
import concurrent.futures as cf
import gzip, os, re, subprocess, sys, tempfile
sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.join(os.getcwd(), "tools"))
import program_identity as PI                          # noqa: E402
from pcrecbench import adapters as _ad                  # noqa: E402
from pcrecbench import subbench as _sb                  # noqa: E402
from pcrecbench import record as _rec                   # noqa: E402
from pcrecbench import capability as _cap               # noqa: E402
import selfcheck as _sc                                 # noqa: E402

OUT = sys.argv[1]
MAIN_BUILD = os.environ.get("B154_BUILD", "/home/pcrec/projects/pcrec-bench/build")
OLD, NEW = "d6c5e71a5", "6a59f8296"
BIN = {p: os.path.join(MAIN_BUILD, "pcrec-%s/build/pcrec" % p) for p in (OLD, NEW)}
HARNESS = os.path.join(MAIN_BUILD, "pcrec-%s/build/pcrec-harness" % NEW)
LEVER = ["--harness=product"]
DENY = ["-fno-long-lookaround-dfa"]
# signature (pcrec flags after `--features all`) -> arms at the new pin
LEVER_SIGS = {
    (): {"lever": LEVER, "leverdeny": LEVER + DENY, "levernorevend": LEVER + ["-fno-rev-end"]},
    ("-e", "utf8"): {"lever": LEVER, "leverdeny": LEVER + DENY},
    ("--no-captures",): {"lever": LEVER, "leverdeny": LEVER + DENY},
}


def signatures():
    """-> {sig_name: (flags, [testee ids], encoding)} over the pinned roster."""
    a = _ad.discover()["pcrec"]
    sig = {}
    for t in sorted(a.testees()):
        if a.is_local(t):
            continue
        c = a.config(t)
        if c.get("compiler", "pcrec") != "pcrec":
            continue        # [B154] the lookprod testees ARE the lever arms below
        sig.setdefault(tuple(c["flags"]), []).append(t)
    out = {}
    for flags, tids in sig.items():
        name = min(tids, key=len)
        enc = "utf8" if "utf8" in flags else "byte"
        out[name] = (list(flags), tids, enc)
    return out


LOOK = (b"(?=", b"(?!", b"(?<=", b"(?<!")
LEVER_SETS = ("syntax", "utf8")
SET_ORDER = ("email", "loglines", "litrun", "sentinel", "subst", "unusual", "syntax",
             "utf8", "capability", "bounded", "altwide")


def has_look(text):
    return any(k in bytes(text) for k in LOOK)


def population(sigs):
    jobs = []
    dirs = dict(_sc.subbench_dirs())
    order = [s for s in SET_ORDER if s in dirs] + sorted(s for s in dirs if s not in SET_ORDER)
    for setname in order:
        sb = _sb.find(setname)
        senc = getattr(sb, "encoding", "byte")
        for p in sb.patterns:
            text = sb.pattern_bytes(p.name)
            fs = "free-spacing" in _cap.pattern_requires(p)
            forms = (("plain", text), ("whole", _rec.whole_subject_text(text, fs)))
            for sname, (flags, _t, enc) in sorted(sigs.items()):
                if enc != senc:
                    continue
                arms = LEVER_SIGS.get(tuple(flags[2:]), {})
                if setname not in LEVER_SETS and not has_look(text):
                    arms = {}
                for form, t in forms:
                    jobs.append((sb.id, p.name, sname, form, flags, t, arms))
    return jobs


def one(job):
    sid, pid, sname, form, flags, pat, arms = job
    key = "%s__%s__%s__%s" % (sid.replace("@", "-"), pid, sname, form)
    res = []
    with tempfile.TemporaryDirectory(dir=OUT) as tmp:
        runs = [("old", BIN[OLD], flags), ("new", BIN[NEW], flags)]
        runs += [("arm_" + a, HARNESS, flags + f) for a, f in sorted(arms.items())]
        for tag, binary, fl in runs:
            t, sz, err = emit_sized(binary, fl, pat, os.path.join(tmp, tag))
            if t is not None:
                with gzip.open(os.path.join(OUT, "%s.%s.gz" % (key, tag)), "wb") as fh:
                    fh.write(t.encode("utf-8", "surrogateescape"))
            elif err:
                with open(os.path.join(OUT, "%s.%s.err" % (key, tag)), "w") as fh:
                    fh.write(err)
            res.append("%s=%s" % (tag, "%s:%s" % sz if t is not None else "0"))
    return [sid, pid, sname, form, key, ";".join(res)]


WARN = re.compile(rb"large artifact: (\d+) bytes of emitted C source \((\d+) of code\)")


def emit_sized(binary, flags, pat, workdir):
    os.makedirs(workdir, exist_ok=True)
    out = os.path.join(workdir, "a.c")
    try:
        r = subprocess.run([binary, "-p", "rx", "-fcomments", "--warn-emit-bytes=1"]
                           + list(flags) + ["-o", out, "--pattern", bytes(pat)],
                           capture_output=True, env=PI.C_ENV, timeout=600)
    except subprocess.TimeoutExpired:
        return None, ("-", "-"), "TIMEOUT 600 s"
    if r.returncode != 0:
        return None, ("-", "-"), r.stderr.decode("utf-8", "replace")[-2000:]
    ms = WARN.findall(r.stderr)
    sz = (ms[-1][0].decode(), ms[-1][1].decode()) if ms else ("-", "-")
    parts = []
    for p in (out, out[:-2] + ".h"):
        if os.path.exists(p):
            with open(p, "rb") as fh:
                parts.append(fh.read().decode("utf-8", "surrogateescape"))
    return PI.SEP.join(parts), sz, None


def main():
    os.makedirs(OUT, exist_ok=True)
    sigs = signatures()
    with open(os.path.join(OUT, "signatures.tsv"), "w") as fh:
        for n, (flags, tids, enc) in sorted(sigs.items()):
            fh.write("%s\t%s\t%s\t%s\n" % (n, enc, " ".join(flags), ",".join(tids)))
    jobs = population(sigs)
    idx = os.path.join(OUT, "index.tsv")
    have = set()
    if os.path.exists(idx):
        with open(idx) as fh:
            for ln in fh.read().splitlines()[1:]:
                c = ln.split("\t")
                if len(c) == 6:
                    have.add(c[4])
    todo = [j for j in jobs if "%s__%s__%s__%s" % (j[0].replace("@", "-"), j[1], j[2], j[3]) not in have]
    print("jobs=%d signatures=%d resumed=%d todo=%d" % (len(jobs), len(sigs), len(have), len(todo)), flush=True)
    done = 0
    new = not os.path.exists(idx)
    with open(idx, "a") as fh, \
            cf.ProcessPoolExecutor(int(os.environ.get("B154_JOBS", "2"))) as ex:
        if new:
            fh.write("set\tpattern\tsig\tform\tkey\tsizes\n")
        for r in ex.map(one, todo, chunksize=1):
            fh.write("\t".join(r) + "\n")
            done += 1
            fh.flush()
            if done % 500 == 0:
                print("progress %d/%d" % (done, len(todo)), flush=True)
    print("rows=%d" % done)


if __name__ == "__main__":
    main()
