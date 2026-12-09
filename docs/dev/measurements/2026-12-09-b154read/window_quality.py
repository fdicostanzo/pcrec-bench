from xpin import *
import re
for r in sorted([x for x in IDX if x['timestamp'].startswith('2026-12-09') and x['status']],key=lambda x:x['timestamp']):
    setup,_=R.read_record('/home/pcrec/projects/pcrec-bench/store/'+r['path'])
    e=setup['environment']['load']; ta=setup['trial_agreement']
    note=setup.get('note','')
    m=re.search(r'occupancy after the run ([\d.]+)% busy',note)
    print(r['subbench'],r['testee_id'].split('_',2)[-1][:34],r['timestamp'][11:16]+'Z',r['status'],'agree' if ta['verdict']=='agree' else ta['verdict'],e['verdict'],e['before']['load1'],e['after']['load1'],'after_occ',m.group(1) if m else '-',setup['record_id'][-17:])
