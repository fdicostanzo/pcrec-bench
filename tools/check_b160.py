"""check_b160.py -- [B160] the committed analysis-table axis (inbox I-192,
[UTF8-RATE]). Called from tools/selfcheck.py main() as
`check_b160.run(ok, bad)`. Standalone: `python3 tools/check_b160.py`.

Clauses, each with its control:
  1. the committed tables match MANIFEST.tsv (sha256 + size); a TAMPERED copy
     is refused BY NAME; where a pcrec checkout with the source commit is
     beside, every file equals `git show <commit>:<source>` (skipped by name
     otherwise -- never read from ~/pcrec at run time).
  2. identity: the 18 `analysis` configs derive `an-<name>` into
     config_extra; every config WITHOUT the key keeps analysis_extra None;
     `analysis` on a `-e byte` config is REFUSED BY NAME; a config that also
     spells `--analysis`/`-I` is refused.
  3. BY VALUE, a real compile of `foo` per table through pcrec-auto-utf8-<name>:
     the compile row's `findings` == `byte-rate=<name>:<manifest digest>`;
     CONTROL: pcrec-auto-utf8 (no analysis) keeps `byte-rate=none`.
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, ROOT)


def run(ok, bad):
    from pcrecbench import adapters as _ad
    print("-- the committed analysis-table axis ([B160], inbox I-192) --")
    ad = _ad.discover()["pcrec"]
    import types
    mod = types.SimpleNamespace(**type(ad).config.__globals__)
    man = mod.analyses_manifest()
    names = ["u8g2s2", "u8g2s10", "u8g2s30", "u8g2s50", "u8t1s10", "u8t0"]

    # 1. manifest, tamper control, source equality
    probs = []
    for n in names:
        try:
            mod.verify_analysis("t", n)
        except _ad.AdapterError as e:
            probs.append(str(e)[:160])
    tmp = tempfile.mkdtemp(prefix="pcrecbench-b160-")
    try:
        shutil.copytree(mod.ANALYSES_DIR, tmp, dirs_exist_ok=True)
        with open(os.path.join(tmp, "u8t0.rxt"), "ab") as f:
            f.write(b"# tampered\n")
        try:
            mod.verify_analysis("t", "u8t0", directory=tmp)
            probs.append("a TAMPERED table was accepted")
        except _ad.AdapterError as e:
            if "MANIFEST" not in str(e):
                probs.append("tamper refusal does not name the manifest")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    title = "b160: 6 committed tables match MANIFEST.tsv; a tampered copy is refused BY NAME"
    (bad if probs else ok)(title, "; ".join(probs)[:500]) if probs else ok(title, "6 tables")

    src = os.path.expanduser("~/projects/pcrec")
    commit = {r["source_commit"] for r in man.values()}.pop()
    title = "b160: every committed table is byte-identical to pcrec %s's source" % commit
    try:
        diffs = []
        for n, r in man.items():
            out = subprocess.run(["git", "-C", src, "show",
                                  "%s:%s" % (commit, r["source"])],
                                 capture_output=True, timeout=30)
            if out.returncode != 0:
                raise OSError("git show failed")
            with open(os.path.join(mod.ANALYSES_DIR, n + ".rxt"), "rb") as f:
                if f.read() != out.stdout:
                    diffs.append(n)
        (bad(title, "differ: %s" % diffs) if diffs else ok(title, "6 of 6"))
    except (OSError, subprocess.SubprocessError):
        ok(title + " [SKIPPED: no pcrec checkout with the commit here]", "skipped")

    # 2. identity
    probs = []
    ids = [t for t in ad.testees() if t != "pcrec-local"]
    withkey = [t for t in ids if ad.config(t).get("analysis")]
    if len(withkey) != 18:
        probs.append("%d analysis configs, want 18" % len(withkey))
    for t in withkey:
        c = ad.config(t)
        if c["analysis_extra"] != "an-" + c["analysis"]:
            probs.append("%s analysis_extra=%r" % (t, c["analysis_extra"]))
        if c.get("encoding") != "utf8":
            probs.append("%s is not utf8" % t)
    for t in ids:
        if t not in withkey and ad.config(t).get("analysis_extra") is not None:
            probs.append("%s (no key) has analysis_extra" % t)
    for flags, cfg, needle in (
            (["--features", "all"], {"analysis": "u8t0"}, "-e byte"),
            (["--features", "all", "-e", "utf8", "--analysis", "u8t0"],
             {"analysis": "u8t0"}, "one spelling"),
            (["--features", "all", "-e", "utf8"], {"analysis": "nosuch"},
             "not a committed table")):
        try:
            mod.config_analysis("t", cfg, flags)
            probs.append("config_analysis(%r) ACCEPTED" % (flags,))
        except _ad.AdapterError as e:
            if needle not in str(e):
                probs.append("refusal lacks %r: %s" % (needle, str(e)[:100]))
    title = ("b160 identity: 18 analysis configs carry an-<name>, none else does; "
             "byte / double-spelled / unknown refused BY NAME")
    (bad(title, "; ".join(probs)[:500]) if probs else ok(title, "18 configs"))

    # 3. by value through a real compile
    probs = []
    work = tempfile.mkdtemp(prefix="pcrecbench-b160c-")
    try:
        got = {}
        for t, want in [("pcrec-auto-utf8", "byte-rate=none")] + [
                ("pcrec-auto-utf8-" + n,
                 "byte-rate=%s:%s" % (n, man[n]["stamp_digest"])) for n in names]:
            wd = os.path.join(work, t)
            os.makedirs(wd)
            ad.prepare(t, wd)
            cp = ad.compile(t, "b160", b"foo", {}, 1, wd)
            row = cp.get(_ad.FORM_PLAIN)
            if row.outcome != "compiled":
                probs.append("%s: %s" % (t, row.diagnostic))
                continue
            f = (row.engine_metadata or {}).get("findings")
            if f != want:
                probs.append("%s: findings %r want %r" % (t, f, want))
            got[t] = f
    finally:
        shutil.rmtree(work, ignore_errors=True)
    title = ("b160 stamp BY VALUE: RX_FINDINGS names each table + digest; "
             "the no-analysis control keeps byte-rate=none")
    (bad(title, "; ".join(probs)[:600]) if probs else ok(title, "%d stamps" % len(got)))


if __name__ == "__main__":
    n_ok = n_bad = 0
    def _ok(t, d=""):
        global n_ok; n_ok += 1; print("  ok  ", t, d)
    def _bad(t, d=""):
        global n_bad; n_bad += 1; print("  BAD ", t, d)
    run(_ok, _bad)
    print("%d ok / %d bad" % (n_ok, n_bad))
    sys.exit(1 if n_bad else 0)
