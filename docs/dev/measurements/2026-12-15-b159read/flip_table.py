"""b159read: render flip_cells.tsv's 64 program-moved cells as one markdown table per pattern (short / large / match ratio + verdict letter). F = faster (median below twin median - IQR and moved max < twin min), S = SLOWER (row 2), s = slower under the floor, n = null."""
import csv, os, collections
d=os.path.dirname(os.path.abspath(__file__))
T=collections.OrderedDict()
for r in csv.DictReader(open(os.path.join(d,'flip_cells.tsv')),delimiter='\t'):
    if r['program_moved']!='1': continue
    L={'faster':'F','SLOWER':'S','slower<floor':'s','null':'n'}[r['row2_verdict']]
    T.setdefault((r['set'],r['pattern']),{})[r['regime']]=f"x{float(r['ratio']):.3f} {L}"+('' if r['spec_named']=='0' else ' (named)')
out=['| set | pattern | short | large | match (whole-subject) |','|---|---|---|---|---|']
for (s,p),v in T.items(): out.append(f"| {s} | `{p}` | {v.get('short','-')} | {v.get('large','-')} | {v.get('match','-')} |")
open(os.path.join(d,'flip_table.md'),'w').write('\n'.join(out)+'\n'); print('\n'.join(out))
