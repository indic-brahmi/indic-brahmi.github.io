"""Recreate the small offline extracts from the downloaded language datasets.
Usage: python source/snapshot.py DIRECTORY
DIRECTORY contains languages.csv, values.csv, codes.csv and langtags.json.
See research/README.md for provenance. No names are used as join keys.
"""
import csv,sys,json,hashlib
from pathlib import Path
from collections import defaultdict
raw=Path(sys.argv[1])
out=Path(__file__).resolve().parents[1]/'research'
def read(n):
    with (raw/n).open(encoding='utf-8-sig',newline='') as f:yield from csv.DictReader(f)
data={r['ID']:r for r in read('languages.csv')}
names={r['ID']:r['Name'] for r in read('codes.csv')}
ind={k:r for k,r in data.items() if r['Level']=='language' and 'IN' in r['Countries'].split(';')}
values={(r['Language_ID'],r['Parameter_ID']):names[r['Code_ID']] for r in read('values.csv')
        if r['Language_ID'] in ind and r['Parameter_ID'] in ('aes','category')}
glotto=[dict(name=r['Name'],iso=r['ISO639P3code'],glotto=k,
        family=data.get(r['Family_ID'],{}).get('Name','Isolate' if r['Is_Isolate']=='true' else ''),
        category=values.get((k,'category'),''),aes=values.get((k,'aes'),'')) for k,r in ind.items()]
# These five regional variants omit an explicit three-letter code in this release.
fallback={'bn-IN':'ben','bo-IN':'bod','en-IN':'eng','ne-IN':'nep','ur-IN':'urd'}
items=json.loads((raw/'langtags.json').read_text())
tags=[]
for r in items:
    if r.get('tag','_').startswith('_'):continue
    if not (r.get('region')=='IN' or 'IN' in r.get('regions',[])):continue
    code=r.get('iso639_3') or fallback[r['tag']]
    # Project selection. For Tulu only include the Tulu-Tigalari orthography.
    if code=='tcy' and r['script']!='Tutg':continue
    tags.append([code,r['name'],r['script'],r['tag'],'primary' if r.get('region')=='IN' else 'additional'])
assert len(glotto)==519 and len(tags)==776
assert len({x['iso'] for x in glotto if x['iso']})==sum(bool(x['iso']) for x in glotto)
snapshot={'glottolog':glotto,'langtags':tags,'date':next(x['date'] for x in items if x.get('tag')=='_version'),
          'sha256':{f:hashlib.sha256((raw/f).read_bytes()).hexdigest() for f in ('languages.csv','codes.csv','values.csv','langtags.json')}}
(out/'snapshot.json').write_text(json.dumps(snapshot,ensure_ascii=False,indent=1)+'\n',encoding='utf8')
print(len(glotto),'Glottolog records and',len(tags),'tag records')
