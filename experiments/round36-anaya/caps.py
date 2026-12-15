#!/usr/bin/env python3
"""A posteriori stress test: any 1 fixed pair of endpoint symbols.
Uses an independent parser of IVTFF Lz positions, not check.py."""
import os, re, hashlib, json
from pathlib import Path
from collections import Counter
def scan(root,fn):
    data=(root/fn).read_text(encoding='ascii',errors='replace')
    gc='GC2a' in fn; valid=re.compile('[A-Za-z0-9.]+' if gc else '[a-z.]+')
    # Outer PISCES labels = .2 to .20; for the 3 non-ring top sections take
    # next Lz set after first Cc. Other panels take first Lz after first Cc.
    rows={}
    for block in re.split(r'(?=^<f[0-9]+[rv][0-9]?>\s+<!)',data,flags=re.M):
        if not re.match(r'<[^>]+>\s+<!.*\$I=Z',block):continue
        p=block[1:block.index('>')]
        if p in rows:raise ValueError('unexpected double page')
        seen=False;rows[p]={}
        for l in block.splitlines():
            if not l.startswith('<'+p+'.'):continue
            hdr,s=l.split('>',1)
            if hdr.endswith('Cc'):
                if seen:break
                seen=True
            if not(seen and hdr.endswith('Lz')):continue
            rows[p][hdr[1:].split(',')[0]]=re.sub(r'<[^>]+>','',s).strip()
    all_labs={i:w for pp in rows.values()for i,w in pp.items()}
    assert len(rows)==12 and len(all_labs)==174
    good={i:w for i,w in all_labs.items()if valid.fullmatch(w)}
    assert all(not w.startswith('.')and not w.endswith('.')and '..'not in w for w in good.values())
    uncertain=len(all_labs)-len(good)
    patterns={'full':lambda s:[s], 'first_word':lambda s:s.split('.')[:1], 'any_word':lambda s:s.split('.')}
    results={}
    q,y=('4','9') if gc else ('q','y')
    for k,f in patterns.items():
        h=Counter(a for w in good.values() for a in sorted({s[0]+s[-1]for s in f(w)}))
        maxn=max(h.values())
        results[k]={'observed_qy':h[q+y],'winner':sorted(x for x in h if h[x]==maxn),
                     'max_observed':maxn,'max_if_ambiguous_all_pass':maxn+uncertain}
    assert [id for id,w in good.items() if w.startswith(q)and w.endswith(y)]==['f73v.21']
    assert [id for id,w in all_labs.items() if q in re.sub(r'@\d+;','',w)]==['f73v.21']
    return {'panel_slots':{p:len(v)for p,v in rows.items()},'clear':len(good),'ambiguous':uncertain,
            'literal_exception':good['f73v.21'],'endpoint_caps':results}
if __name__=='__main__':
    root=Path(os.environ.get('VM_ROOT','..'))
    primary=json.loads(Path('report.json').read_text())
    out={}
    for fn in ['ZL3b-n.txt','calendar/IT2a-n.txt','calendar/RF1b-er.txt','calendar/GC2a-n.txt']:
        v=Path(fn).name[:2]; rec=scan(root,fn)
        assert rec['clear']==primary[v]['zodiac']['outer']['firm_label']['n']
        assert rec['endpoint_caps']['full']['observed_qy']==primary[v]['zodiac']['outer']['firm_label']['both']
        out[v]=rec
    print(json.dumps(out,indent=1,sort_keys=True))
