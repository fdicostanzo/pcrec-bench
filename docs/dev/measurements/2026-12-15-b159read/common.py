"""b154read: shared helpers. Reads jsonl records directly with pcrecbench.reduce (no store load)."""
import sys, json, glob, statistics
sys.path.insert(0, '/home/pcrec/projects/pcrec-bench')
from pcrecbench import reduce as R
STORE = '/home/pcrec/projects/pcrec-bench/store/records'
SCR = '/var/tmp/pcrecbench/b154win/scratch-store/records'

def iqr(v):
    v = sorted(v)
    if len(v) < 2: return 0.0
    q = statistics.quantiles(v, n=4, method='inclusive')
    return q[2] - q[0]

def set_cells(path):
    setup, rows = R.read_record(path)
    cells = {k: R.reduce_set_cell(v) for k, v in R.cells_from_record(rows).items()}
    comp = {}
    for r in rows:
        if r.get('kind') == 'compile':
            comp.setdefault((r['pattern_id'], r.get('form', 'plain')), r)
    return setup, cells, comp

def rec(set_ver, testee_dir, ts_prefix=None, root=STORE):
    fs = sorted(glob.glob(f'{root}/{set_ver}/{testee_dir}/*.jsonl'))
    if ts_prefix: fs = [f for f in fs if ts_prefix in f]
    return fs

REG = {'short-subject-search': 'short', 'large-subject-throughput': 'large', 'match-compliance': 'match'}

FLOOR = 1.044   # checkers.md bench section row 2: the noise floor (D206 addendum 4)

def verdict(m, t):
    """Two readings on one pair (m, t = (median, iqr, min, max, sums)).
    row2   = checkers.md row 2 as amended: MOVED median > TWIN median + TWIN IQR AND MOVED/TWIN > 1.044 -> 'SLOWER'.
    I-185  = disjoint trial intervals (moved min > twin max)  -> 'RED' reading.
    Combined label: SLOWER (row 2) / slower<floor (median+IQR condition met or disjoint, ratio <= floor) / faster (disjoint, moved max < twin min) / null."""
    mm, mi, mmin, mmax = m[:4]; tm, ti, tmin, tmax = t[:4]
    r = mm / tm
    if mm > tm + ti and r > FLOOR:
        return 'SLOWER'
    if (mm > tm + ti) or mmin > tmax:
        return 'slower<floor' if r > 1 else 'null'
    if mm < tm - ti and mmax < tmin:
        return 'faster'
    return 'null'

def disjoint_slower(m, t):
    return m[2] > t[3]

def stat(c):
    if c is None or not c.sums or c.median_ns is None: return None
    return (c.median_ns, iqr(c.sums), min(c.sums), max(c.sums), list(c.sums))

def load_arm(sv, tdir, ts=None):
    f = rec(sv, tdir, ts)
    assert len(f) >= 1, (sv, tdir)
    f = f[-1] if not ts else f[-1]
    setup, cells, comp = set_cells(f)
    return setup, cells, comp, f
