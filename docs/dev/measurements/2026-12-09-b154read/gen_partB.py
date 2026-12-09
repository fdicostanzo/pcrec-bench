import pickle,collections,statistics
out=pickle.load(open('/var/tmp/pcrecbench/b154read/partB.pkl','rb'))
def ident(o):
    a,b=(o['old_prog3'],o['new_prog3']) if o['old_prog3'] not in ('None','') and o['new_prog3'] not in ('None','') else (o['old_prog'],o['new_prog'])
    return a==b
def strict(o):
    olo,ohi=o['old_rng']; nlo,nhi=o['new_rng']
    return 'better' if nhi<olo else ('worse' if nlo>ohi else 'same')
def banded(o):
    s=strict(o); r=o['new']/o['old']
    return 'better' if (s=='better' and r<0.90) else ('worse' if (s=='worse' and r>1.10) else 'same')
cells=collections.OrderedDict()
for o in out:
    k=(o['sb']+(':'+o['tag'] if o['tag'] else ''),o['pattern'],o['regime'],o['form'])
    cells.setdefault(k,{})[o['basis']]=o
RG={'short-subject-search':'short','large-subject-throughput':'large','match-compliance':'match','call-stream':'calls'}
FM={'plain':'plain','whole-subject':'whole'}
L=['| set | pattern | regime | form | old pin (same machine) -> 6a59f8296 | n subj | ratio [interval] | strict | banded (>10%) | rev-end stamp at 6a59f8296 | program | cross-machine earliest pin: ratio |','|---|---|---|---|---|---|---|---|---|---|---|---|']
tc=collections.Counter(); tb=collections.Counter(); idc=collections.Counter()
rows_tsv=['set\tpattern\tregime\tform\tbasis\told_pin\told_ver\told_machine\told_record\tnew_record\tncommon\tn_new\told_ns\tnew_ns\tratio\tlo\thi\tstrict\tbanded\tnew_dfa_scan\tnew_dfa_start\tnew_engine\tprogram_identical']
for k,b in cells.items():
    s=b.get('same'); a=b.get('any')
    for basis,o in (('same',s),('any',a)):
        if o and o['old'] and o['new']:
            r=o['new']/o['old']; lo=o['new_rng'][0]/o['old_rng'][1]; hi=o['new_rng'][1]/o['old_rng'][0]
            rows_tsv.append('\t'.join(map(str,[k[0],k[1],k[2],k[3],basis,o['old_pin'],o['old_ver'],o['old_machine'],o['old_rid'],o['new_rid'],o['ncommon'],o['n_new'],round(o['old'],2),round(o['new'],2),round(r,4),round(lo,4),round(hi,4),strict(o),banded(o),o['new_scan'],o['new_start'],o['new_engine'],ident(o)])))
    if not s or not s['old'] or not s['new']:
        L.append(f"| {k[0]} | {k[1]} | {RG.get(k[2],k[2])} | {FM.get(k[3],k[3])} | (no comparable number: expectation-failing at both pins) | | | | | | | |")
        continue
    r=s['new']/s['old']; lo=s['new_rng'][0]/s['old_rng'][1]; hi=s['new_rng'][1]/s['old_rng'][0]
    st=strict(s); bd=banded(s); tc[st]+=1; tb[bd]+=1; idc[ident(s)]+=1
    x=''
    if a and a['old'] and a['new'] and a['old_pin']!=s['old_pin']:
        x=f"{a['old_pin']}@{a['old_ver']}: x{a['new']/a['old']:.4f}"
    elif a and not (a['old'] and a['new']): x='n/a'
    L.append(f"| {k[0]} | {k[1]} | {RG.get(k[2],k[2])} | {FM.get(k[3],k[3])} | {s['old_pin']}@{s['old_ver']} -> 6a59f8296 | {s['ncommon']}/{s['n_new']} | x{r:.3f} [{lo:.3f}, {hi:.3f}] | {st} | {bd} | {s['new_scan']} / {s['new_start']} ({s['new_engine']}) | {'identical' if ident(s) else 'changed'} | {x} |")
open('/home/pcrec/projects/pcrec-bench/worktrees/b154read/docs/dev/measurements/2026-12-09-b154read/partB_table.md','w').write('\n'.join(L)+'\n')
open('/home/pcrec/projects/pcrec-bench/worktrees/b154read/docs/dev/measurements/2026-12-09-b154read/partB_cells.tsv','w').write('\n'.join(rows_tsv)+'\n')
print(len(cells),'cells;',dict(tc),dict(tb),dict(idc))
# by stamp
for lab,f in (('rev-end stamped',lambda o:o['new_scan']=='rev-end'),('not rev-end',lambda o:o['new_scan']!='rev-end')):
    c=collections.Counter(); cb=collections.Counter()
    for k,b in cells.items():
        s=b.get('same')
        if s and s['old'] and s['new'] and f(s): c[strict(s)]+=1; cb[banded(s)]+=1
    print(lab,dict(c),dict(cb))
# by set
for sb in sorted({k[0] for k in cells}):
    c=collections.Counter()
    for k,b in cells.items():
        s=b.get('same')
        if k[0]==sb and s and s['old'] and s['new']: c[banded(s)]+=1
    print(sb,dict(c))
