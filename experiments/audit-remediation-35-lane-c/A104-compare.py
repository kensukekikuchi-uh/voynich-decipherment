#!/usr/bin/env python3
"""Audit deltas without editing the original A104 package.
Pass an A104 archive (three old geometry datasets); one optional directory for napdb HTML."""
from pathlib import Path
import json, sys, hashlib, re, html, importlib.util
from collections import namedtuple
old=Path(sys.argv[1]).resolve()
sys.path.insert(0,str(old))
import assess
J=lambda f:json.loads((old/f).read_text())
saved=J('scores.json')
plate=[x for x in saved['records'] if x['plate']=='90']
other=[x for x in saved['records'] if x['plate']=='31']
assert len(plate)==3 and len(other)==2
assert (other[0]['join_margin'],other[0]['height'],other[0]['ambiguous'])==(16.19,21.0,True)
p=plate[1]
assert (p['ordinal'],p['x'],p['join'],p['join_margin'],p['height'])==('C','C','L',45.66,18)
N=Path(sys.argv[2]) if len(sys.argv)>2 else Path('/tmp/vm-units/plant/napdb.html')
assert hashlib.sha256(N.read_bytes()).hexdigest()==J('sources.json')['napdb.html']['sha256']
raw=[re.findall('<dd class="col-7">(.*?)</dd>',r) for r in N.read_text().split('</article>') if re.search('data/images/',r)]
rows=[(r[6],r[4]) for r in raw if r[5]=='90']; assert len(rows)==3
# These are COMPLETED HYPOTHETICAL romanizations to probe code behavior, NOT independent readings.
# Titles remain [ARR-E..?]/[TH?-E?-LY..?] in the observational scores.
probe=['mandragora arren','mandragora thelu']
frozen=[(assess.key(i,rows),assess.key(i,rows,True)) for i in probe]
assert frozen==[(None,None),(None,None)]
# Optional explanatory diagnostic. Do not apply this across any other stored title.
alternates=[]
for where,title in rows:
    flex=re.fullmatch(r'(\w+) \((\w+)\) (\w+)',title)
    if flex:
        main,alt,adj=flex.groups()
        for head in (main,alt):
            alternates.append((where,assess.shape(head+' '+adj)))
extra=[[side for side,r in alternates if r==assess.shape(i)] for i in probe]
assert extra==[['C'],['R']]
print(json.dumps(dict(old_normalized=saved['normalized'],XC_central=p,XXXI_left=other[0],index_rows=rows,
                     hypothetical_full_strings=probe,original_mode=frozen,expanded_as_new_diagnostic_only=extra),ensure_ascii=False,indent=2))
