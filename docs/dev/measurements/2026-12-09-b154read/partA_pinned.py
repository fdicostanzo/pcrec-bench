from common import *
import pickle
T='pcrec_6a59f8296_auto-caps-simdna'
arms={'lever':T+'_harness-product','lever-norevend':T+'_norevend-harness-product','default':T}
data={}
for a,t in arms.items():
    f=rec('lookflip@0.1',t); assert len(f)==1,f
    setup,cells,comp=set_cells(f[0]); data[a]=(setup,cells,comp)
    e=setup['environment']['load']
    print(a, setup['record_id'], setup['status'], setup['trial_agreement']['verdict'], e['verdict'], e['before']['load1'], e['after']['load1'])
pats=sorted({k[0] for k in data['default'][1]})
meta={a:{p:{k:data[a][2][(p,'plain')]['engine_metadata'].get(k) for k in ('engine','engine_sel','dfa_scan','dfa_start','dfa_match','program_sha256','program_sha256_v3','emit_bytes','artifact_bytes','req_run','req_byte','vm_start_scan')} for p in pats if (p,'plain') in data[a][2]} for a in arms}
out=[]
for p in pats:
  for reg in ('short-subject-search','large-subject-throughput'):
      row={}
      for a in arms:
        c=data[a][1].get((p,reg,'plain'))
        row[a]=None if (c is None or c.median_ns is None) else (c.median_ns,iqr(c.sums),min(c.sums),max(c.sums),c.sums,c.n_subjects)
      out.append((p,reg,row))
pickle.dump((out,meta),open('/var/tmp/pcrecbench/b154read/partA.pkl','wb'))
for p,reg,row in out:
    s=f'{p:22s} {reg[:5]:5s} '
    for a in arms:
        r=row[a]; s+=f' {a}: '+('NA' if r is None else f'{r[0]:.1f}/iqr{r[1]:.1f}/n{r[5]}')
    print(s)
print()
for p in pats:
    print(p, *[ (meta[a].get(p) or {}).get('engine','-')+'/'+str((meta[a].get(p) or {}).get('dfa_scan'))+'/'+str((meta[a].get(p) or {}).get('program_sha256','-'))[:6] for a in arms])
