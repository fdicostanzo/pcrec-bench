"""b159read: per-subject structure of the named syntax/utf8 SLOWER cells (moved vs twin, same set): the subjects carrying the delta."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
P9='pcrec_9d90cb691_auto-caps-simdna'
def load(sv,t,ts):
    f=[x for x in rec(sv,t) if ts in x]; setup,rows=R.read_record(f[0]); return R.cells_from_record(rows)
CASES=[('syntax@0.2',P9,P9+'_nolonglookarounddfa','20261215T040137Z','20261215T031836Z',[('lka-pos','large-subject-throughput','plain'),('lka-verb','large-subject-throughput','plain'),('lkb-pos','large-subject-throughput','plain'),('lkb-pos','match-compliance','whole-subject'),('lka-nonatomic','match-compliance','whole-subject')]),
       ('utf8@0.1',P9+'_utf8',P9+'_nolonglookarounddfa-utf8','20261215T044512Z','20261215T052152Z',[('asr-lb-fixed','large-subject-throughput','plain')])]
for sv,m,t,tm,tt,ks in CASES:
    cM=load(sv,m,tm); cT=load(sv,t,tt)
    for k in ks:
        rs=[]
        for s in cM[k]:
            a=R.reduce_set_cell({s:cM[k][s]}).median_ns; b=R.reduce_set_cell({s:cT[k][s]}).median_ns
            if a is None or b is None: continue
            rs.append((a-b,s,a,b))
        rs.sort(reverse=True); tot=sum(x[0] for x in rs)
        print(f"\n{sv} {k[0]} {REG[k[1]]} ({k[2]}): {len(rs)} subjects, sum delta {tot:+.1f} ns")
        for x in rs[:4]: print(f"   {x[1]:24s} {x[0]:+12.1f} ns ({100*x[0]/tot:5.1f}% of the cell delta)  moved {x[2]:.1f} twin {x[3]:.1f} x{x[2]/x[3]:.3f}")
