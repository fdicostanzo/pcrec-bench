"""b156read Part A: D195 verdict, lever vs default at the SAME pin (8ebbb8813), with the 12-09 (6a59f8296) ratio beside it."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import *
import pickle, json
P8='pcrec_8ebbb8813_auto-caps-simdna'; P6='pcrec_6a59f8296_auto-caps-simdna'
SETS=[('lookflip@0.1',P8,P8+'_harness-product',P8+'_norevend-harness-product'),
      ('syntax@0.2',P8,P8+'_harness-product',None),
      ('utf8@0.1',P8+'_utf8',P8+'_utf8-harness-product',None)]
OLD={'lookflip@0.1':(P6,P6+'_harness-product',P6+'_norevend-harness-product')}
META=('engine','engine_sel','dfa_scan','dfa_start','program_sha256_v3','emit_bytes')
def load(sv,t,ts=None):
    s,c,comp,f=load_arm(sv,t,ts)
    return dict(setup=s,cells=c,comp=comp,file=os.path.basename(f))
out={}
rows=[]
for sv,tw,lv,nr in SETS:
    A={'default':load(sv,tw),'lever':load(sv,lv)}
    if nr: A['norev']=load(sv,nr)
    old=None
    if sv in OLD:
        o=OLD[sv]; old={'default':load(sv,o[0],'20261209'),'lever':load(sv,o[1],'20261209'),'norev':load(sv,o[2],'20261209')}
    out[sv]=A
    for a in A: 
        s=A[a]['setup']; e=s['environment']['load']
        print(sv,a,A[a]['file'],s['status'],s['trial_agreement']['verdict'],e['verdict'],e['before']['load1'],e['after']['load1'],file=sys.stderr)
    for k in sorted(A['default']['cells']):
        pat,reg,form=k
        if k not in A['lever']['cells']: continue
        T=stat(A['default']['cells'][k])
        if T is None: continue
        for arm in ('lever','norev'):
            if arm not in A: continue
            if arm=='norev' and not pat.startswith('end-'): continue
            M=stat(A[arm]['cells'][k])
            if M is None: continue
            v=verdict(M,T)
            r=M[0]/T[0]
            r_old=None; v_old=None
            if old and k in old['default']['cells'] and k in old[arm]['cells']:
                To=stat(old['default']['cells'][k]); Mo=stat(old[arm]['cells'][k])
                if To and Mo: r_old=Mo[0]/To[0]; v_old=verdict(Mo,To)
            cm=lambda a,key:A[a]['comp'].get((pat,form),{}).get('engine_metadata',{}).get(key)
            rows.append(dict(set=sv,arm=arm,pat=pat,reg=REG[reg],M=M,T=T,ratio=r,verdict=v,r_old=r_old,v_old=v_old,
              route_tw=f"{cm('default','engine')}/{cm('default','dfa_scan')}",route_mv=f"{cm(arm,'engine')}/{cm(arm,'dfa_scan')}",
              emit_tw=cm('default','emit_bytes'),emit_mv=cm(arm,'emit_bytes'),form=form,disj=disjoint_slower(M,T),moved=(cm('default','program_sha256_v3')!=cm(arm,'program_sha256_v3'))))
pickle.dump((rows,{sv:{a:(A[a]['setup']['record_id'],A[a]['setup']['status'],A[a]['setup']['environment']['load']) for a in A} for sv,A in out.items()}),open('/var/tmp/pcrecbench/b156read/partA.pkl','wb'))
print(len(rows))
