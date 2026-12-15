"""b159read part 5: sentinel open vs close tonight (9d90cb691, short regime, 15 patterns), and vs b156's pair (8ebbb8813, 12-13) and 12-09's (6a59f8296): geomean of per-pattern median ratios."""
import sys, os, math; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
def ld(pin,ts):
    f=[x for x in rec('sentinel@0.1',f'pcrec_{pin}_auto-caps-simdna') if ts in x]; assert len(f)==1,(pin,ts,f)
    s,c,comp=set_cells(f[0]); e=s['environment']['load']
    meta=(s['record_id'],s['status'],s['trial_agreement']['verdict'],e['verdict'],e['before']['load1'],e['after']['load1'],e['before']['sampled_at'],e['after']['sampled_at'])
    return {k:stat(v) for k,v in c.items() if v is not None},meta
S={}; Mm={}
for nm,pin,ts in [('9d9 open','9d90cb691','20261215T010315Z'),('9d9 close','9d90cb691','20261215T074851Z'),('8eb open','8ebbb8813','T070433Z'),('8eb close','8ebbb8813','T141428Z'),('6a5 open','6a59f8296','20261209T060337Z'),('6a5 close','6a59f8296','20261209T123104Z')]:
    S[nm],Mm[nm]=ld(pin,ts); print(nm,Mm[nm])
def cmp(a,b,reg='short-subject-search',outl=0.05):
    ks=sorted(k for k in set(S[a])&set(S[b]) if k[1]==reg)
    rs=[S[a][k][0]/S[b][k][0] for k in ks]; g=math.exp(sum(map(math.log,rs))/len(rs))
    return f"{a} / {b} [{reg[:5]}]: n={len(rs)} geomean x{g:.4f} min x{min(rs):.3f} max x{max(rs):.3f}; |d|>5%: "+str([(k[0],round(r,3)) for k,r in zip(ks,rs) if abs(r-1)>outl])
regs=sorted({k[1] for k in S['9d9 open']}); print(regs)
for reg in regs:
    for a,b in [('9d9 close','9d9 open'),('8eb close','8eb open'),('6a5 close','6a5 open'),('9d9 open','8eb open'),('9d9 close','8eb close'),('9d9 open','6a5 open')]:
        print(cmp(a,b,reg))
# also drift in the max-minus-min spread of the sentinel
