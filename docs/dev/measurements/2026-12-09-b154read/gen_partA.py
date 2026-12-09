import pickle
out,meta=pickle.load(open('/var/tmp/pcrecbench/b154read/partA.pkl','rb'))
import json,glob
f=glob.glob('/home/pcrec/projects/pcrec-bench/store/records/lookflip@0.1/*_harness-product/*.jsonl')[0]
s=json.loads(open(f).readline()); canon={p['pattern_id']:p['canonical_text'] for p in s['patterns']}
ROW={'end-lb-c-z':'7','end-nlb-c-z':'8','end-nlb-nl-c-dollar':'9','end-ab-lb-dollar':'10','end-ab-nlb-dollar':'11','end-alt-z-lb':'12','end-empty-alt-dash':'13','end-empty-alt-w':'14','reach-dense':'15','grow-nlb-x300':'16a','grow-lb-a300':'16b','grow-lb-alnum36':'16c','grow-lb-ab64':'16d','layered-k4':'16e','floor':'ctl'}
order=list(ROW)
def v(m,t):  # moved vs twin
    mm,ti=m[0],t[0]; tq=t[1]
    return 'SLOWER' if mm>ti+tq else ('FASTER' if mm<ti-tq else 'NOT SLOWER (within IQR)')
lines=[]
lines.append('| row | pattern | regime | VM twin (default) median / IQR | LEVER median | lever/twin | verdict | LEVER+no-rev-end median | /twin | verdict | engine/scan: twin -> lever -> norevend |')
lines.append('|---|---|---|---|---|---|---|---|---|---|---|')
tally={'lever':{},'norev':{}}
for p in order:
  for reg,rn in (('short-subject-search','short (48 subj)'),('large-subject-throughput','large (9 subj)')):
    row=[r for r in out if r[0]==p and r[1]==reg][0][2]
    t=row['default']; l=row['lever']; n=row['lever-norevend']
    vl=v(l,t); vn=v(n,t)
    tally['lever'][vl]=tally['lever'].get(vl,0)+1
    if p.startswith('end-'): tally['norev'][vn]=tally['norev'].get(vn,0)+1
    m=lambda a:meta[a][p]
    st=f"{m('default')['engine']}/{m('default')['dfa_scan']} -> {m('lever')['engine']}/{m('lever')['dfa_scan']} -> {m('lever-norevend')['engine']}/{m('lever-norevend')['dfa_scan']}"
    nrs=f"{n[0]:,.1f} | x{n[0]/t[0]:.3f} | {vn}" if p.startswith('end-') else '- | - | -'
    lines.append(f"| {ROW[p]} | `{canon[p].replace("|","\\|")}` ({p}) | {rn} | {t[0]:,.1f} / {t[1]:,.1f} | {l[0]:,.1f} | x{l[0]/t[0]:.3f} | **{vl}** | {nrs} | {st} |")
open('/home/pcrec/projects/pcrec-bench/worktrees/b154read/docs/dev/measurements/2026-12-09-b154read/partA_pinned_table.md','w').write('\n'.join(lines)+'\n')
print('\n'.join(lines)); print(tally)
