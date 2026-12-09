from xpin import *
import math
def sset(path):
    setup,cm,comp,shas=load_cells(path)
    return setup,{k[0]:R.reduce_set_cell(v) for k,v in cm.items() if k[1]=='short-subject-search'}
recs=[r for r in IDX if r['subbench']=='sentinel' and r['testee_id'] in ('pcrec_6a59f8296_auto-caps-simdna','pcrec_d6c5e71a5_auto-caps-simdna','pcrec_cb32eda28_auto-caps-simdna') and r['machine_id']=='ryzen7700x' and r['status']=='measured']
recs=sorted(recs,key=lambda r:r['timestamp'])
for r in recs[-8:]: print(r['testee_id'].split('_')[1],r['timestamp'])
def pick(pin,hh):
    c=[r for r in recs if r['testee_id'].split('_')[1]==pin and r['timestamp'].startswith(hh)]
    return c[-1]
S={}
S['6a59 open']=pick('6a59f8296','2026-12-09T06'); S['6a59 close']=pick('6a59f8296','2026-12-09T12')
d=[r for r in recs if r['testee_id'].split('_')[1]=='d6c5e71a5' and r['timestamp'].startswith('2026-11-24')]
S['d6c5 open']=d[0]; S['d6c5 close']=d[-1]
V={}
for k,r in S.items():
    setup,c=sset(r['path']); V[k]={p:x.median_ns for p,x in c.items()}; V[k+'_rid']=setup['record_id']; 
    V[k+'_load']=(setup['environment']['load']['verdict'],setup['environment']['load']['before']['load1'],setup['environment']['load']['after']['load1'],setup['status'])
def cmp(a,b):
    ps=sorted(set(V[a])&set(V[b])); rs=[V[a][p]/V[b][p] for p in ps]
    g=math.exp(sum(math.log(x) for x in rs)/len(rs)); 
    return g,min(rs),max(rs),len(rs),[ (p,round(x,3)) for p,x in zip(ps,rs) if abs(x-1)>0.05]
for a,b in [('6a59 close','6a59 open'),('d6c5 close','d6c5 open'),('6a59 open','d6c5 open'),('6a59 close','d6c5 close')]:
    print(a,'/',b,cmp(a,b))
for k in S: print(k,V[k+'_rid'],V[k+'_load'])
