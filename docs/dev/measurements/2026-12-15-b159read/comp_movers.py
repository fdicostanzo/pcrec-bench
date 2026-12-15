"""b159read part 4b: the 29 changed patterns' cells against pcre2-jit / pcre2-utf-jit / pcre2-interp, moved arm beside twin arm (from comp_cells.tsv). Prints a table and tallies."""
import sys, os, pickle, csv, collections
d=os.path.dirname(os.path.abspath(__file__))
rows,meta=pickle.load(open('/var/tmp/pcrecbench/b159read/flip.pkl','rb'))
mv={(x['set'],x['pat'],x['reg']) for x in rows if x['moved']}
RN={'short-subject-search':'short','large-subject-throughput':'large','match-compliance':'match'}
C={}
for r in csv.DictReader(open(os.path.join(d,'comp_cells.tsv')),delimiter='\t'):
    C[(r['set'].split('@')[0],r['pattern'],RN[r['regime']],r['arm'],r['engine'])]=r
tally=collections.Counter()
print('set\tpattern\tregime\tengine\tmoved/engine (status)\ttwin/engine (status)\tflip ratio')
fr={(x['set'],x['pat'],x['reg']):x['r'] for x in rows}
for k in sorted(mv):
    for e in ('pcre2-jit','pcre2-interp','pcre2-utf-jit'):
        m=C.get(k+('moved',e)); t=C.get(k+('twin',e))
        if not m or not t: continue
        f=lambda r: f"x{float(r['ratio']):.3f} ({r['status'].split(':')[-1]})" if r['ratio'] else r['status']
        print(f"{k[0]}\t{k[1]}\t{k[2]}\t{e}\t{f(m)}\t{f(t)}\tx{fr[k]:.3f}")
        tally[(e,m['status'].split(':')[-1],t['status'].split(':')[-1])]+=1
print()
for k,v in sorted(tally.items()): print(k,v)
