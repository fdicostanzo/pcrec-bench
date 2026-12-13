"""b156read part 4: capability x pcrec-auto, 8ebbb8813 vs the pinned 6a59f8296 record (same machine). Common subjects (id + sha256), set-grain reduction."""
import sys, os, glob, collections, statistics, math, pickle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
ST='/home/pcrec/projects/pcrec-bench/store/records/capability@0.4/'
def load(d,ts):
    f=glob.glob(ST+d+f'/*{ts}*.jsonl'); assert len(f)==1; setup,rows=R.read_record(f[0])
    sha={s['subject_id']:s['sha256'] for s in setup['subjects']}
    cm=collections.defaultdict(dict)
    for r in R.set_grain_rows(rows):
        if r.get('kind')=='match': cm[(r['pattern_id'],r['regime'],r.get('form','plain'))].setdefault(r['subject_id'],[]).append(r)
    comp={(r['pattern_id'],r.get('form','plain')):r['engine_metadata'] for r in rows if r.get('kind')=='compile' and 'engine_metadata' in r}
    return setup,sha,cm,comp
n_s,n_sha,n_cm,n_comp=load('pcrec_8ebbb8813_auto-caps-simdna','20261213')
o_s,o_sha,o_cm,o_comp=load('pcrec_6a59f8296_auto-caps-simdna','20261209T070737Z')
print(n_s['record_id'],o_s['record_id'],file=sys.stderr)
CH={'wild-logparse-base10num-grok':'K185','wild-logparse-base10num-noatomic':'K185','hex8-bounded':'K185','wild-secrets-github-pat':'K182','negation-scope-lookbehind-var':'K182'}
rows=[]
for k,ns in sorted(n_cm.items()):
    if k not in o_cm: continue
    os_=o_cm[k]; common=[s for s in ns if s in os_ and n_sha.get(s)==o_sha.get(s)]
    if not common: continue
    a=R.reduce_set_cell({s:ns[s] for s in common}); b=R.reduce_set_cell({s:os_[s] for s in common})
    if a.median_ns is None or b.median_ns is None: rows.append((k,None,None,None,len(common))); continue
    r=a.median_ns/b.median_ns; lo=min(a.sums)/max(b.sums); hi=max(a.sums)/min(b.sums)
    rows.append((k,r,lo,hi,len(common),a.median_ns,b.median_ns))
ok=[x for x in rows if x[1] is not None]
chg=[x for x in ok if x[0][0] in CH]; null=[x for x in ok if x[0][0] not in CH]
print('cells compared',len(rows),'ok',len(ok),'no-number',[x[0] for x in rows if x[1] is None])
d=sorted(abs(x[1]-1) for x in null)
print('null band (program-identical):',len(null),'median ratio %.4f'%statistics.median(x[1] for x in null),'p95|d| %.4f p99 %.4f max %.4f'%(d[int(.95*(len(d)-1))],d[int(.99*(len(d)-1))],d[-1]))
for reg in ('short-subject-search','large-subject-throughput'):
    rs=[x[1] for x in null if x[0][1]==reg]; print(reg,len(rs),'geomean x%.4f'%math.exp(sum(map(math.log,rs))/len(rs)),'median %.4f'%statistics.median(rs))
print('beyond 5%:',[(x[0][0],x[0][1][:5],round(x[1],3),'strict' if (x[2]>1 or x[3]<1) else 'overlap') for x in null if abs(x[1]-1)>0.05])
print('program-changed rows (census: K185 x3, K182 x2):')
for x in chg:
    k=x[0]; nm=n_comp.get((k[0],k[2]),{}); om=o_comp.get((k[0],k[2]),{})
    print(f"  {k[0]:36} {k[1][:5]:5} {k[2][:5]:5} x{x[1]:.3f} [{x[2]:.3f},{x[3]:.3f}] n={x[4]} {x[5]:,.1f} vs {x[6]:,.1f} cause={CH[k[0]]} emit {om.get('emit_bytes')}->{nm.get('emit_bytes')} scan {om.get('dfa_scan')}->{nm.get('dfa_scan')} prefilter {om.get('dfa_prefilter')}->{nm.get('dfa_prefilter')}")
import csv
w=csv.writer(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'partD_cells.tsv'),'w'),delimiter='\t'); w.writerow(['pattern','regime','form','ratio','lo','hi','n_common','new_ns','old_ns','cause'])
for x in rows:
    w.writerow([x[0][0],x[0][1],x[0][2]]+([f'{x[1]:.4f}',f'{x[2]:.4f}',f'{x[3]:.4f}',x[4],f'{x[5]:.1f}',f'{x[6]:.1f}'] if x[1] else ['','','',x[4],'','']) +[CH.get(x[0][0],'')])
