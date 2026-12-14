"""docs/dev/measurements/probe_b159repin_denyid.py -- [B159] (lane b159repin, 2026-12-14, inbox I-189):
is the DENY arm's program at 9d90cb691 (`pcrec` + F + -fno-long-lookaround-dfa) the SAME PROGRAM as the 8ebbb8813
DEFAULT (`pcrec` + F)? Compile-only. Reuses probe_b159repin_census's job list (every pattern of every sub-bench, plain +
whole, the per-set variants) and emit(); compares tools/program_identity normalize_v3 (v2 shown). Both builds are abi >= 115
(the twin split is in both), so NO t115 fold is needed. Classes: same / DIFFERS (+ the moved stamps) / refused-both /
refusal-mover.
    python3 docs/dev/measurements/probe_b159repin_denyid.py OUT.tsv [JOBS]    (run from the repo root, nice'd)"""
import concurrent.futures as cf
import os, sys, tempfile
OUT = sys.argv[1]
JOBS = int(sys.argv[2]) if len(sys.argv) > 2 else 2
sys.argv = [sys.argv[0], "/dev/null", str(JOBS), "9d90cb691", "flag"]
sys.path.insert(0, os.path.join(os.getcwd(), "docs", "dev", "measurements"))
import probe_b159repin_census as P            # noqa: E402
PI = P.PI
OLD, NEW = "8ebbb8813", "9d90cb691"


def emit(pin, flags, pat, workdir):
    """P.emit with the PIN as an ARGUMENT (P.emit reads the module global PIN: with JOBS > 1 two threads
    flipping it race -- the first run of this probe did, 10 spurious rows)."""
    import subprocess
    os.makedirs(workdir, exist_ok=True)
    out = os.path.join(workdir, "a.c")
    b = os.path.join(P.MAIN_BUILD, "pcrec-%s/build/pcrec" % pin)
    try:
        r = subprocess.run(["nice", "-n", "19", "taskset", "-c", "0-5", b, "-p", "rx", "-fcomments",
                            "--warn-emit-bytes=1"] + flags + ["-o", out, "--pattern", bytes(pat)],
                           capture_output=True, env=PI.C_ENV, timeout=900)
    except subprocess.TimeoutExpired:
        return None, "-", "TIMEOUT"
    if r.returncode != 0:
        return None, "-", r.stderr.decode("utf-8", "replace").strip().split("\n")[-1][:140]
    ms = P.WARN.findall(r.stderr)
    sz = "%s:%s" % (ms[-1][0].decode(), ms[-1][1].decode()) if ms else "-"
    parts = []
    for q in (out, out[:-2] + ".h"):
        if os.path.exists(q):
            with open(q, "rb") as fh:
                parts.append(fh.read().decode("utf-8", "surrogateescape"))
    return PI.SEP.join(parts), sz, None


def one(job):
    setid, pname, vname, vflags, form, pat = job
    with tempfile.TemporaryDirectory(dir=P.TMPROOT) as tmp:
        ot, osz, oerr = emit(OLD, vflags, pat, os.path.join(tmp, "o"))
        nt, nsz, nerr = emit(NEW, vflags + [P.DENY], pat, os.path.join(tmp, "n"))
    if ot is None and nt is None:
        cls, moved = "refused-both", ""
    elif ot is None or nt is None:
        cls, moved = "refusal-mover", "old=%s new=%s" % (oerr or "ok", nerr or "ok")
    else:
        so, sn = dict(P.STAMP.findall(ot)), dict(P.STAMP.findall(nt))
        moved = ";".join("%s:%s->%s" % (k, so.get(k), sn.get(k)) for k in sorted(set(so) | set(sn)) if so.get(k) != sn.get(k))
        v3 = PI.normalize_v3(ot) == PI.normalize_v3(nt)
        v2 = PI.program_sha256_of_text(ot) == PI.program_sha256_of_text(nt)
        cls = ("same" if v3 else "DIFFERS") + "(v2-%s)" % ("same" if v2 else "differs")
    return [setid, pname, vname, form, cls, osz, nsz, moved]


def main():
    os.makedirs(P.TMPROOT, exist_ok=True)
    jobs = []
    for n in sorted(os.listdir("bench")):
        if not os.path.exists("bench/%s/subbench.toml" % n):
            continue
        sb = P._sb.find(n)
        for p in sb.patterns:
            text = sb.pattern_bytes(p.name)
            fs = "free-spacing" in P._cap.pattern_requires(p)
            for form, t in (("plain", text), ("whole", P._rec.whole_subject_text(text, fs))):
                for vn, vf in P.variants(sb.id.split("@")[0] if "@" in sb.id else sb.id):
                    jobs.append((sb.id, p.name, vn, vf, form, t))
    rows = []
    with cf.ThreadPoolExecutor(JOBS) as ex:
        for r in ex.map(one, jobs):
            rows.append(r)
    with open(OUT, "w") as fh:
        fh.write("#old=%s new=%s (new = pcrec + F + %s)\n" % (OLD, NEW, P.DENY))
        fh.write("#set\tpattern\tvariant\tform\tclass\temit_old\temit_new\tstamp_moves\n")
        for r in rows:
            fh.write("\t".join(r) + "\n")
    print("B159 DENYID DONE %d rows" % len(rows), file=sys.stderr)


if __name__ == "__main__":
    main()
