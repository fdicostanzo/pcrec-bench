import pickle, csv
out=pickle.load(open('/var/tmp/pcrecbench/b156read/comp.pkl','rb'))
old=pickle.load(open('/var/tmp/pcrecbench/mgr-tail/out.pkl','rb'))
oldc={(o['p'],o['reg'],o['form']):o for o in old if o['sb']=='capability'}
pats={r['pattern'] for r in csv.DictReader(open('/var/tmp/pcrecbench/b154facts/partb_patterns.tsv'),delimiter='\t') if r['set@version'].startswith('capability')}
ENG=['pcrec','pcre2-jit','re2','rust','vs-som']
print('| pattern | regime | tonight: best 3rd-party (pcrec/engine, interval) | per-engine pcrec/engine | 12-09 best (pcrec@6a59f8296/engine) |\n|---|---|---|---|---|')
n=0;loss=0;win=0
for row in out:
    p,reg,form=row['key']
    if p not in pats: continue
    oks={e:row[e][1] for e in ENG[1:] if row[e][0]=='ok'}
    other={e:row[e][0] for e in ENG[1:] if row[e][0]!='ok'}
    n+=1
    if not oks:
        print(f'| {p} | {reg[:5]} | none comparable ({other}) | - | '+(f"{oldc[row['key']]['best']}" if row['key'] in oldc and oldc[row['key']]['best'] else '-')+' |'); continue
    be=max(oks,key=lambda e:oks[e][0])  # engine where pcrec is relatively WORST = fastest engine
    r,lo,hi=oks[be][:3]
    cls='LOSS' if lo>1 else ('win' if hi<1 else 'tie')
    if cls=='LOSS': loss+=1
    if cls=='win': win+=1
    o=oldc.get(row['key']); os_='-' if not o or not o['best'] else f"{o['best'][0]} x{o['best'][1]:.3f}"
    print(f"| {p} | {reg[:5]} | {be} x{r:.3f} [{lo:.3f},{hi:.3f}] {cls} | "+' '.join(f'{e}:{v[0]:.3g}' for e,v in oks.items())+(f" ({other})" if other else '')+f' | {os_} |')
print('cells',n,'vs fastest engine: LOSS',loss,'win',win)
