from common import *
import csv, statistics
rows=list(csv.DictReader(open('/home/pcrec/projects/pcrec-bench/store/index.tsv'),delimiter='\t'))
cap=[r for r in rows if r['subbench']=='capability' and r['testee_id'].startswith('pcrec_') and r['testee_id'].endswith('_auto-caps-simdna') and r['status']=='measured']
cap.sort(key=lambda r:r['timestamp'])
SUBJ=['t-trim-match-60k','t-trim-nearmiss-16k']
PATS=['tail-space-eol','trim-nested-star','tail-digits-eol','tail-word-eoz']
print('record\tmachine\tpin\tpattern\tsubject\tbytes\tmedian_ns_call\tns_per_B\tmin\tmax')
for r in cap:
    setup,rws=R.read_record('/home/pcrec/projects/pcrec-bench/store/'+r['path'])
    by={s['subject_id']:s['bytes_offered'] for s in setup['subjects']}
    cm={}
    for x in rws:
        if x.get('kind')=='match' and x['pattern_id'] in PATS and x['subject_id'] in SUBJ:
            cm.setdefault((x['pattern_id'],x['subject_id'],x['regime']),[]).append(x)
    for (p,s,reg),rr in sorted(cm.items()):
        c=R.reduce_match_cell(rr)
        if c.median_ns is None: print(setup['record_id'][-40:],r['machine_id'],r['testee_id'].split('_')[1],p,s,'none',c.outcome_counts); continue
        b=by.get(s)
        print('\t'.join(map(str,[r['version'],r['machine_id'],r['testee_id'].split('_')[1],p,s,b,round(c.median_ns,1),round(c.median_ns/b,4),round(c.min_ns/b,4),round(c.max_ns/b,4)])))
