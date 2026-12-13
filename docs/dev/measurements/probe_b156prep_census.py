"""docs/dev/measurements/probe_b156prep_census.py -- [B156] (lane b156prep,
2026-12-12, inbox I-185): the compile-only program census for the re-pin
6a59f8296 (abi 114) -> 8ebbb8813 (abi 115), RESTRICTED to tonight's run-list
cells (the full-roster census is OWED after the window).

Cells (I-185's run list, as the lane brief named it):
  lookflip   x {pcrec-auto, pcrec-auto-lookprod, pcrec-auto-lookprod-norevend}
  syntax     x {pcrec-auto, pcrec-auto-lookprod}
  utf8       x {pcrec-auto-utf8, pcrec-auto-lookprod-utf8}
  sentinel   x {pcrec-auto}
  capability x {pcrec-auto}
Every pattern of each set x {plain, whole}, emitted at BOTH pins with the
adapter's own argv shape (`-p rx -fcomments --warn-emit-bytes=1 FLAGS -o OUT
--pattern P`); a lookprod testee's old side is the OLD pin's own
`pcrec-harness` with the same lever (the lever exists at both pins).

IDENTITY. v2 and v3 (tools/program_identity.py) read EVERY abi-115 artifact
changed: abi 115 ([CHECKERS] U3 3d-C, "one twin rule") writes each entry
another entry calls (`_search`, `_match`, `_match_caps`, `_next`, the VM's
`_in` entries) as `static <p>__<entry>`, the exported entry a one-line
forwarder, every internal call naming the twin, and the twins declared
`static` up front. That is scaffold, so this probe adds a CENSUS-SIDE fold
`t115` applied to the NEW text before v3: drop the twin forward
declarations, drop each exported forwarder whose body is exactly `return
<p>__X(...);`, rename the twin definition and every `<p>__X(` call back to
`<p>_X(`, and drop the `static` line that heads a twin definition. A row is
`identical-t115` when v3(old) == v3(t115(new)); anything else is a PROGRAM
change at this pin (3d-A one priming walk / 3d-B primed reseed / K185 seeded
scan-edge entry, or another non-abi merge, D207), listed with its moved
stamps. The RECORD fields `program_sha256` (v2) / `_v3` are untouched.

    python3 docs/dev/measurements/probe_b156prep_census.py OUT.tsv [JOBS]
"""
import concurrent.futures as cf
import os, re, subprocess, sys, tempfile
sys.path.insert(0, os.getcwd())
sys.path.insert(0, os.path.join(os.getcwd(), "tools"))
import program_identity as PI                          # noqa: E402
from pcrecbench import adapters as _ad                  # noqa: E402
from pcrecbench import subbench as _sb                  # noqa: E402
from pcrecbench import record as _rec                   # noqa: E402
from pcrecbench import capability as _cap               # noqa: E402

OUT = sys.argv[1]
JOBS = int(sys.argv[2]) if len(sys.argv) > 2 else 2
MAIN_BUILD = "/home/pcrec/projects/pcrec-bench/build"
OLD, NEW = "6a59f8296", "8ebbb8813"
TMPROOT = "/var/tmp/pcrecbench/b156prep/census_tmp"

CELLS = {
    "lookflip": ["pcrec-auto", "pcrec-auto-lookprod", "pcrec-auto-lookprod-norevend"],
    "syntax": ["pcrec-auto", "pcrec-auto-lookprod"],
    "utf8": ["pcrec-auto-utf8", "pcrec-auto-lookprod-utf8"],
    "sentinel": ["pcrec-auto"],
    "capability": ["pcrec-auto"],
}

TWIN = r"(search|match|match_caps|next|search_in|match_in|match_caps_in)"
_FWD_DECL = re.compile(r"^static [^;{]*\brx__%s\([^;]*\);$" % TWIN)
_TWIN_CALL = re.compile(r"\brx__%s\(" % TWIN)
_DEF_HEAD = re.compile(r"^[A-Za-z_][^;]*\brx_%s\(" % TWIN)
_FWD_BODY = re.compile(r"^\s*return rx__%s\(.*\);$" % TWIN)


def t115(text):
    """Undo abi 115's twin split on ONE artifact's text (census side)."""
    lines = text.split("\n")
    out, i = [], 0
    while i < len(lines):
        ln = lines[i]
        if _FWD_DECL.match(ln):
            i += 1
            continue
        m = _DEF_HEAD.match(ln)
        if m and not ln.rstrip().endswith(";"):
            # an exported forwarder: head (maybe 2 lines), `{`, one return, `}`
            j = i
            while j < len(lines) and lines[j] != "{" and j - i < 4:
                j += 1
            if (j + 2 < len(lines) and lines[j] == "{"
                    and _FWD_BODY.match(lines[j + 1])
                    and _FWD_BODY.match(lines[j + 1]).group(1) == m.group(1)
                    and lines[j + 2] == "}"):
                i = j + 3
                continue
        if ln == "static" and i + 1 < len(lines) and _TWIN_CALL.search(lines[i + 1]):
            # a twin DEFINITION's head, or (the VM's `_in` twins) a two-line
            # `static` declaration that REPLACES the old prototype: drop the
            # `static` line, keep the (renamed) head/declaration
            i += 1
            continue
        if ln.startswith("static ") and _TWIN_CALL.search(ln) and not ln.rstrip().endswith(";"):
            ln = ln[len("static "):]
        out.append(_TWIN_CALL.sub(lambda mm: "rx_%s(" % mm.group(1), ln))
        i += 1
    return "\n".join(out)


WARN = re.compile(rb"large artifact: (\d+) bytes of emitted C source \((\d+) of code\)")
STAMP = re.compile(r'^#define (RX_[A-Z0-9_]+) (.*)$', re.M)


def emit(binary, flags, pat, workdir):
    os.makedirs(workdir, exist_ok=True)
    out = os.path.join(workdir, "a.c")
    try:
        r = subprocess.run(["nice", "-n", "19", "taskset", "-c", "0-5", binary, "-p", "rx",
                            "-fcomments", "--warn-emit-bytes=1"] + list(flags)
                           + ["-o", out, "--pattern", bytes(pat)],
                           capture_output=True, env=PI.C_ENV, timeout=600)
    except subprocess.TimeoutExpired:
        return None, None, "TIMEOUT"
    if r.returncode != 0:
        return None, None, r.stderr.decode("utf-8", "replace").strip().split("\n")[-1][:160]
    ms = WARN.findall(r.stderr)
    sz = "%s:%s" % (ms[-1][0].decode(), ms[-1][1].decode()) if ms else "-"
    parts = []
    for p in (out, out[:-2] + ".h"):
        if os.path.exists(p):
            with open(p, "rb") as fh:
                parts.append(fh.read().decode("utf-8", "surrogateescape"))
    return PI.SEP.join(parts), sz, None


def argv_of(cfg, pin):
    comp = cfg.get("compiler", "pcrec")
    b = os.path.join(MAIN_BUILD, "pcrec-%s/build/%s" % (pin, comp))
    return b, list(cfg["flags"])


def one(job):
    setid, pid, tid, form, pat, cfg = job
    with tempfile.TemporaryDirectory(dir=TMPROOT) as tmp:
        res = {}
        for side, pin in (("old", OLD), ("new", NEW)):
            b, fl = argv_of(cfg, pin)
            res[side] = emit(b, fl, pat, os.path.join(tmp, side))
    (ot, osz, oerr), (nt, nsz, nerr) = res["old"], res["new"]
    if ot is None and nt is None:
        cls, moved = "refused-both", ""
    elif ot is None or nt is None:
        cls, moved = "refusal-mover", "old=%s new=%s" % (oerr or "ok", nerr or "ok")
    else:
        so, sn = dict(STAMP.findall(ot)), dict(STAMP.findall(nt))
        mv = ["%s:%s->%s" % (k, so.get(k), sn.get(k))
              for k in sorted(set(so) | set(sn)) if so.get(k) != sn.get(k) and k != "RX_ABI"]
        moved = ";".join(mv)
        v2 = PI.program_sha256_of_text(ot) == PI.program_sha256_of_text(nt)
        v3o = PI.normalize_v3(ot)
        v3n = PI.normalize_v3(nt)
        if v3o == v3n:
            cls = "identical-v3"
        elif v3o == PI.normalize_v3(t115(nt)):
            cls = "identical-t115" + ("+stamp" if mv else "")
        else:
            cls = "PROGRAM-CHANGED"
        if v2:
            cls += "(v2-same)"
    return [setid, pid, tid, form, cls, osz or "-", nsz or "-", moved]


def main():
    os.makedirs(TMPROOT, exist_ok=True)
    a = _ad.discover()["pcrec"]
    jobs = []
    for setname, tids in CELLS.items():
        sb = _sb.find(setname)
        for p in sb.patterns:
            text = sb.pattern_bytes(p.name)
            fs = "free-spacing" in _cap.pattern_requires(p)
            for form, t in (("plain", text), ("whole", _rec.whole_subject_text(text, fs))):
                for tid in tids:
                    jobs.append((sb.id, p.name, tid, form, t, a.config(tid)))
    rows = []
    with cf.ThreadPoolExecutor(JOBS) as ex:
        for r in ex.map(one, jobs):
            rows.append(r)
            print("\t".join(r[:5]), file=sys.stderr, flush=True)
    with open(OUT, "w") as fh:
        fh.write("#set\tpattern\ttestee\tform\tclass\temit_old\temit_new\tstamp_moves\n")
        for r in rows:
            fh.write("\t".join(r) + "\n")
    print("CENSUS DONE %d rows" % len(rows), file=sys.stderr)


if __name__ == "__main__":
    main()
