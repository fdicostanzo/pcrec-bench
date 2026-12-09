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
