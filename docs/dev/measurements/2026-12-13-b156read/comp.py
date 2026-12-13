"""b156read part 3: same-window competitor comparison on capability@0.4 (pcrec-auto vs pcre2-jit, re2, rust, vectorscan block-som).
Per (pattern, regime, form): subjects common to both records (same subject_id AND subject sha256), identical pattern text, set-grain reduction
(pcrecbench.reduce, median over 5 trials of the per-trial sum), ratio = pcrec / engine (>1 = pcrec SLOWER), interval [min/max, max/min]. Read-only."""
import sys, os, glob, collections, pickle, json
sys.path.insert(0, '/home/pcrec/projects/pcrec-bench')
from pcrecbench import reduce as R
ST='/home/pcrec/projects/pcrec-bench/store/records/capability@0.4/'
D={'pcrec':'pcrec_8ebbb8813_auto-caps-simdna','pcre2-jit':'libpcre2_10.46_jit-caps-simdna','re2':'re2_11.0.0_default-caps-simdna','rust':'rust_1.13.1_default-caps-simdna','vs-som':'vectorscan_5.4.11_block-som-nocaps-simd'}
def load(d):
    f=glob.glob(ST+d+'/*20261213*.jsonl'); assert len(f)==1; setup,rows=R.read_record(f[0])
    sha={s['subject_id']:s['sha256'] for s in setup['subjects']}
    txt={p['pattern_id']:(p.get('canonical_text') or p.get('text') or p.get('pattern')) for p in setup['patterns']}
    cm=collections.defaultdict(dict)
    for r in R.set_grain_rows(rows):
        if r.get('kind')=='match': cm[(r['pattern_id'],r['regime'],r.get('form','plain'))].setdefault(r['subject_id'],[]).append(r)
    comp={(r['pattern_id'],r.get('form','plain')):r['outcome'] if 'outcome' in r else None for r in rows if r.get('kind')=='compile'}
    return setup,sha,txt,cm,comp
L={k:load(v) for k,v in D.items()}
for k,(s,*_) in L.items():
    t=s['testee']; print(k,s['record_id'],s['status'],t.get('captures'),t.get('grain','full'),s['environment']['load']['verdict'],file=sys.stderr)
psetup,psha,ptxt,pcm,pcomp=L['pcrec']
out=[]
for key,psubs in sorted(pcm.items()):
    p,reg,form=key
    row={'key':key}
    for e in D:
        if e=='pcrec': continue
        s,sha,txt,cm,comp=L[e]
        if key not in cm or txt.get(p)!=ptxt.get(p): row[e]=('absent',None); continue
        subs=cm[key]; common=[x for x in psubs if x in subs and sha.get(x)==psha.get(x)]
        if len(common)<max(1,len(psubs)//2): row[e]=('few-common',None); continue
        a=R.reduce_set_cell({x:psubs[x] for x in common}); b=R.reduce_set_cell({x:subs[x] for x in common})
        if a.median_ns is None: row[e]=('PCREC-FAIL',None); continue
        if b.median_ns is None: row[e]=('wrong' if b.n_wrong else 'gave-up/failed',None); continue
        r=a.median_ns/b.median_ns; lo=min(a.sums)/max(b.sums); hi=max(a.sums)/min(b.sums)
        row[e]=('ok',(r,lo,hi,len(common),len(psubs),a.median_ns,b.median_ns))
    out.append(row)
pickle.dump(out,open('/var/tmp/pcrecbench/b156read/comp.pkl','wb'))
print(len(out))
