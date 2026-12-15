#!/usr/bin/env python3
from hashlib import sha256
from pathlib import Path
import csv,io,json,sys,re
from collections import Counter,defaultdict
t=Path(sys.argv[1] if len(sys.argv)>1 else 'candidate.tsv').read_bytes()
assert sha256(t).hexdigest()=='d5f36f8ac7ca61c03a296f1676e9aee012b8376961e7ef3df1d60c482e3bc564'
w=Path('windows.json').read_bytes()
assert sha256(w).hexdigest()=='0486965104863b753cdd997294bc6aaf3ca826d332761c318bc547837836ab39'
d=defaultdict(list)
for row in json.loads(w):
    match=re.fullmatch(r'(IT|ZL):(f\d+[rv])\d*\.\d+.*',row['locus'])
    assert match, row
    d[match.group(1),match.group(2),'.'.join(row['words'])].append('%s:%s-%s'%(row['locus'],row['startDotField1'],row['lastDotField1']))
rows=list(csv.DictReader(io.StringIO(t.decode()),delimiter='\t'))
assert len(rows)==len({r['id'] for r in rows})==294
hits=[]
for r in rows:
    f,s=r['face'],r['sequence']
    assert f in {'f7v','f68r','f102r'}
    assert len(s.split('.'))>=3
    h={ed:d[ed,f,s] for ed in ('IT','ZL')}
    hits.append(dict(id=r['id'],IT=int(bool(h['IT'])),ZL=int(bool(h['ZL'])),IT_hits=';'.join(h['IT']),ZL_hits=';'.join(h['ZL'])))
out=Path('blind-results.tsv')
with out.open('w',newline='') as f:
    c=csv.DictWriter(f,fieldnames=list(hits[0]),delimiter='\t',lineterminator='\n'); c.writeheader(); c.writerows(hits)
print('n,IT,ZL,IT_or_ZL',len(rows),sum(q['IT'] for q in hits),sum(q['ZL'] for q in hits),sum(max(q['ZL'],q['IT']) for q in hits))
print('length distribution',Counter(len(r['sequence'].split('.')) for r in rows))
print('num real_windows',sum(map(len,d.values())))
print(sha256(out.read_bytes()).hexdigest())

