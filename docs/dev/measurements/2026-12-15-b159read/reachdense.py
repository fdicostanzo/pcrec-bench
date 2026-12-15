"""b159read: reach-dense short x1.093 (full lookflip@0.2) vs x0.929 on the 0.1 subjects: the NEW subjects' share of the moved-minus-twin sum."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
P9='pcrec_9d90cb691_auto-caps-simdna'
def load(t,ts):
    f=[x for x in rec('lookflip@0.2',t) if ts in x]; setup,rows=R.read_record(f[0]); return R.cells_from_record(rows),setup
cM,sM=load(P9,'20261215T030234Z'); cT,_=load(P9+'_nolonglookarounddfa','20261215T023927Z')
ids01={s['subject_id'] for s in R.read_record([x for x in rec('lookflip@0.1','pcrec_8ebbb8813_auto-caps-simdna') if '20261213T072030Z' in x][0])[0]['subjects']}
k=('reach-dense','short-subject-search','plain')
new=[(s,R.reduce_set_cell({s:cM[k][s]}).median_ns,R.reduce_set_cell({s:cT[k][s]}).median_ns) for s in cM[k] if s not in ids01]
old=[(s,R.reduce_set_cell({s:cM[k][s]}).median_ns,R.reduce_set_cell({s:cT[k][s]}).median_ns) for s in cM[k] if s in ids01]
for nm,L in (('NEW',new),('0.1',old)):
    a=sum(x[1] for x in L); t=sum(x[2] for x in L); print(nm,len(L),f'moved {a:.1f} twin {t:.1f} delta {a-t:+.1f} ratio x{a/t:.3f}')
for x in sorted(new,key=lambda x:x[1]-x[2],reverse=True): print('  ',x[0],f'{x[1]:.1f} {x[2]:.1f} {x[1]-x[2]:+.1f}')
