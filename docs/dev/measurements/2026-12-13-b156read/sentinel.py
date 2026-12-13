"""b156read part 2: sentinel open vs close (window drift) and vs 12-09's pair. Short regime, per-pattern medians; geomean ratio."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import math
def ld(pin,ts):
    f=[x for x in rec('sentinel@0.1',f'pcrec_{pin}_auto-caps-simdna') if ts in x]
    assert len(f)==1,(pin,ts,f)
    s,c,comp=set_cells(f[0]); e=s['environment']['load']
    meta=(s['record_id'],s['status'],s['trial_agreement']['verdict'],e['verdict'],e['before']['load1'],e['after']['load1'])
    return {k:stat(v) for k,v in c.items() if v is not None},meta
S={}
S['8eb open'],m1=ld('8ebbb8813','T070433Z'); S['8eb close'],m2=ld('8ebbb8813','T141428Z')
fs=sorted(os.path.basename(x) for x in rec('sentinel@0.1','pcrec_6a59f8296_auto-caps-simdna'))
print(fs)
S['6a5 open'],m3=ld('6a59f8296','20261209T060337Z'); S['6a5 close'],m4=ld('6a59f8296','20261209T123104Z')
for m in (m1,m2,m3,m4): print(m)
def cmp(a,b,reg='short-subject-search',outl=0.05):
    ks=sorted(k for k in set(S[a])&set(S[b]) if k[1]==reg)
    rs=[S[a][k][0]/S[b][k][0] for k in ks]
    g=math.exp(sum(map(math.log,rs))/len(rs))
    return f"{a} / {b} [{reg[:5]}]: n={len(rs)} geomean x{g:.4f} min x{min(rs):.3f} max x{max(rs):.3f}; |d|>5%: "+str([(k[0],round(r,3)) for k,r in zip(ks,rs) if abs(r-1)>outl])
for a,b in [('8eb close','8eb open'),('6a5 close','6a5 open'),('8eb open','6a5 open'),('8eb close','6a5 close')]:
    print(cmp(a,b))
