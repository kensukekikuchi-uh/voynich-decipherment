#!/usr/bin/env python3
"""Reproduce the locator, not an OCR-based reading of the incunable."""
from pathlib import Path
import gzip,hashlib,json,re,sys
p=Path(sys.argv[1])
for raw in (Path(__file__).parent/'INPUTS.tsv').read_text().splitlines():
    if raw.startswith('historical\t'):
        _,f,h,_=raw.split('\t')
        assert hashlib.sha256((p/f).read_bytes()).hexdigest()==h,f
a=json.loads(gzip.decompress((p/'plin1469-pageindex.gz').read_bytes()))
s=gzip.decompress((p/'plin1469-search.gz').read_bytes())
m=json.loads((p/'pliniussecundus00plin.json').read_text())['metadata']
def show(pattern):
    return [{'offset':k.start(),'index':next(i for i,(lo,hi,*_) in enumerate(a) if lo<=k.start()<hi)}
            for k in re.finditer(pattern,s,re.I|re.S)]
assert m['date']=='1469'
x={'publication':[m['date'],m['publisher'],m['contributor']], 'locator_not_witness':show(rb'epiphoras.{0,30}bubu'),'following_text':show(rb'referre.{0,40}ruti'),
   'confirmed_manually_image':'plin1469-n556.jpg', 'PIL_xyxy':[54,1535,1254,1660]}
assert x['locator_not_witness']==[{'offset':2307297,'index':557}]
print(json.dumps(x,ensure_ascii=False,indent=2))
