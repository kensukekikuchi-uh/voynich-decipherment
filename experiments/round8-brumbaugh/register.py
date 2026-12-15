#!/usr/bin/env python3
"""Produce a derivative digit-only test carrier from Table 1; see REGISTER.md."""
import hashlib,json,sys,re
from pathlib import Path
DIG='12345678912345678246813579'
table=str.maketrans('abcdefghijklmnopqrstuvwxyz',DIG)
def digest(s):return hashlib.sha256(s.encode('utf-8')).hexdigest()
def project(s):
    assert re.fullmatch('[a-z]+',s),s
    d=s.translate(table)
    return d[:-2]+'9' if s.endswith('us') else d
def build(raw):
    ret=[]
    for no,w,z in raw:
        if no in [20,99]:continue
        x,y=[s.split()[0].lower().replace('(','').replace(')','') for s in (w,z)]
        if not (re.fullmatch('[a-z]+',x) and re.fullmatch('[a-z]+',y)):continue
        ret.append({'id':no,'H':project(x),'T':project(y),'H_us':x.endswith('us'),'T_us':y.endswith('us'),'same':x==y,'H_sha':digest(x),'T_sha':digest(y)})
    assert [r['id'] for r in ret]==[x for x in range(1,133) if x not in (20,48,59,60,99,127)]
    return ret
if __name__=='__main__':
    out=build(json.loads(Path(sys.argv[1]).read_text()))
    print(len(out),'headword pairs',sum(r['same'] for r in out),'identical')
    dest=Path('register.json')
    data=json.dumps(out,indent=1,sort_keys=True)+'\n'
    if '--check' in sys.argv:assert data==dest.read_text()
    else:dest.write_text(data)
    print(digest(data))

