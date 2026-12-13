import pickle,os
rows,_=pickle.load(open('/var/tmp/pcrecbench/b156read/partA.pkl','rb'))
H=os.path.dirname(os.path.abspath(__file__))
sel=[r for r in rows if r['verdict'] in('SLOWER','slower<floor') and (r['moved'] or r['set'].startswith('lookflip'))]
o=['| set | arm | pattern | regime | verdict | TWIN trial sums (ns/set) | MOVED trial sums (ns/set) |','|---|---|---|---|---|---|---|']
for r in sel:
    o.append(f"| {r['set'].split('@')[0]} | {r['arm']} | {r['pat']} | {r['reg']} | {r['verdict']} | {', '.join(f'{x:,.1f}' for x in r['T'][4])} | {', '.join(f'{x:,.1f}' for x in r['M'][4])} |")
open(os.path.join(H,'partA_trials.md'),'w').write('\n'.join(o)+'\n'); print('\n'.join(o))
