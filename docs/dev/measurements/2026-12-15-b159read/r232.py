"""b159read part 3: r232's shapes, per subject. moved (pcrec-auto @9d90cb691) vs twin visit 2 (nolookdfa) AND twin visit 1, per subject, for the five new lookflip@0.2 patterns
plus grow-lb-a300 (the existing r232 shape). Writes r232_subjects.tsv; prints per-pattern per-regime: cell ratio, number of subjects slower/faster (ratio vs 1.044 on per-subject median), top delta subjects."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
P9='pcrec_9d90cb691_auto-caps-simdna'
def load(t,ts):
    f=[x for x in rec('lookflip@0.2',t) if ts in x]; assert len(f)==1; setup,rows=R.read_record(f[0]); return R.cells_from_record(rows),setup
cM,sM=load(P9,'20261215T030234Z'); cT2,_=load(P9+'_nolonglookarounddfa','20261215T023927Z'); cT1,_=load(P9+'_nolonglookarounddfa','20261215T011020Z')
size={s['subject_id']:s.get('size_bytes') or s.get('bytes') for s in sM['subjects']}
PATS=['grow-la-y300','zw-lb-foo','zw-la-abc','run-lb-ab-c','run-nlb-ab-cd4','grow-lb-a300']
out=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'r232_subjects.tsv'),'w')
out.write('pattern\tregime\tsubject\tbytes\tmoved_ns\ttwin_v2_ns\tratio_v2\ttwin_v1_ns\tratio_v1\n')
for p in PATS:
  for reg in ('short-subject-search','large-subject-throughput'):
    k=(p,reg,'plain'); rs=[]
    for s in cM[k]:
        a=R.reduce_set_cell({s:cM[k][s]}).median_ns; t2=R.reduce_set_cell({s:cT2[k][s]}).median_ns; t1=R.reduce_set_cell({s:cT1[k][s]}).median_ns
        if None in (a,t2,t1): continue
        rs.append((s,a,t2,t1)); out.write(f"{p}\t{REG[reg]}\t{s}\t{size.get(s)}\t{a:.2f}\t{t2:.2f}\t{a/t2:.3f}\t{t1:.2f}\t{a/t1:.3f}\n")
    cell=R.reduce_set_cell(cM[k]).median_ns/R.reduce_set_cell(cT2[k]).median_ns
    sl=[x for x in rs if x[1]/x[2]>1.044 and x[1]/x[3]>1.044]; fa=[x for x in rs if x[1]/x[2]<1/1.044 and x[1]/x[3]<1/1.044]
    print(f"\n{p} {REG[reg]}: cell x{cell:.3f}; subjects {len(rs)}: slower(both visits, >x1.044) {len(sl)}, faster {len(fa)}, other {len(rs)-len(sl)-len(fa)}; sum moved {sum(x[1] for x in rs):.0f} twin {sum(x[2] for x in rs):.0f}")
    for x in sorted(rs,key=lambda x:-(x[1]-x[2]))[:5]: print(f"   +{x[1]-x[2]:10.1f} ns  {x[0]:24s} moved {x[1]:10.1f} twin {x[2]:10.1f} x{x[1]/x[2]:.3f}  (v1 x{x[1]/x[3]:.3f}) bytes {size.get(x[0])}")
    for x in sorted(rs,key=lambda x:(x[1]-x[2]))[:2]: print(f"   {x[1]-x[2]:10.1f} ns  {x[0]:24s} moved {x[1]:10.1f} twin {x[2]:10.1f} x{x[1]/x[2]:.3f}")
