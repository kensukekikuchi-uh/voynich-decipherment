"""Supplement only: the exact opening rows in Stolfi's 1998 archive."""
import hashlib,gzip,json,re,sys
from pathlib import Path
b=Path(sys.argv[1]).read_bytes()
assert hashlib.sha256(b).hexdigest()=='d29491a847529ff0b5fcff8b51e707b59e093c9629ce0cf2e179c6c8d65d52da'
targets=dict(re.findall(r'(f\d+[rv]) ([a-z]+/[a-z]+/[a-z]+)',Path('PLAN.md').read_text().splitlines()[2]))
assert len(targets)==6
saved={}
for row in gzip.decompress(b).decode('latin1').splitlines():
    m=re.fullmatch(r'<(f\d+[rv])\.P1?\.1;([A-Z])>\s+(.*)',row)
    if m and m[1] in targets:
        p,v,s=m.groups()
        h=s.replace('!','').split('.')[:3]
        assert len(h)==3 and all(re.fullmatch(r'[*a-z]+',a) for a in h)
        assert v not in saved.setdefault(p,{})
        saved[p][v]={'forms':h,'same':sum(x==y for x,y in zip(h,targets[p].split('/')))}
assert set(targets)==set(saved)
print(json.dumps({'first':saved,'n':sum(len(ls) for ls in saved.values()),'matched':sum(x['same'] for w in saved.values() for x in w.values())},indent=1))
