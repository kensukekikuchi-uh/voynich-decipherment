"""Separate straight-string audit: remove every documented boundary."""
import json,os,re,hashlib
from pathlib import Path
from zipfile import ZipFile
from collections import defaultdict
d=json.load(open('results.json'))
z=ZipFile(Path(os.environ.get('VOY_MARG_DATA','.'))/'m43repo.zip')
lines=Path('PLAN.md').read_text().splitlines()[2]
claims={p:tuple(t.split('/')) for p,t in re.findall(r'(f\d+[rv]) ([a-z]+/[a-z]+/[a-z]+)',lines)}
assert len(claims)==6
for edition,results in d.items():
    b=z.read(next(k for k in z.namelist() if k.endswith('/data/corpus/'+edition+'.txt')))
    assert hashlib.sha256(b).hexdigest()==results['source_sha256']
    for scope in ('P','ALL'):
        alltexts=defaultdict(str); allheads={}
        for row in b.decode('latin-1').splitlines():
            if not row.startswith('<f') or ',' not in row.partition('>')[0]:continue
            left,_,right=row[1:].partition('>');p=left.partition('.')[0]
            if scope=='P' and left[-2]!='P':continue
            flat=re.sub(r'<.*?>','',right).translate(str.maketrans('','','.,{} \t'))
            alltexts[p]+=flat
            if p in claims and p not in allheads:
                allheads[p]=right.strip().removeprefix('<%>').split('.')[:3]
        result=results[scope]['joined']
        assert len(alltexts)==result['pages']
        assert all(allheads[p]==result['named'][p]['first'] for p in claims)
        assert all(all(a!=b for a,b in zip(allheads[p],claims[p])) for p in claims)
        assert all(''.join(c) not in text for c in claims.values() for text in alltexts.values())
        assert all(''.join(h) in alltexts[p] for p,h in allheads.items())
        print(edition,scope,len(alltexts),'coordinates 0/18, sequences 0/6, own controls 6/6')
