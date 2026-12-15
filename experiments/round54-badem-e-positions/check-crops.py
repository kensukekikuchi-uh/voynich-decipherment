#!/usr/bin/env python3
"""Verify coordinate provenance and optionally reproduce the view sent to blind readers."""
import csv
import hashlib
import json
import sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
data=Path(sys.argv[1])
here=Path(__file__).resolve().parent
r=json.loads((here/'results.json').read_text())
selector=json.loads((here/'PHYSICAL-SELECTOR.json').read_text())
expected={((v['folio'],v['row'])):v['word'] for k in
  ['noninitial_feed_not_listed','initial_multirun_previous_not_listed','valid_feed_receiver_absent_or_not_listed']
  for v in r['cross_edition_failures'][k]['selected_first_two']}
assert set(expected)=={(x['folio'],x['line']) for x in selector.values()}
with (here/'PHYSICAL-SOURCES.tsv').open() as o:
    for x in csv.DictReader(o,delimiter='\t'):
        p=data/x['folder']/x['file']
        assert hashlib.sha256(p.read_bytes()).hexdigest()==x['sha256'],p
offset={'f7r':(508,2300),'f8r':(1180,1330),'f23v':(921,1290),'f95r2':(6325,925)}
out=Image.new('RGB',(950,630),(236,236,236))
dr=ImageDraw.Draw(out)
for idx,x in selector.items():
    i=int(idx);f=x['folio'];line=x['line'];a,b,c,e=x['xyxy']; count=x['group_count_task']
    raw=Image.open(data/'original'/f'{f}.jpg').convert('RGB')
    g=json.loads((data/'geometry'/f'{f}.json').read_text())
    assert g['release']=='1.3.1'
    words=[w for w in g['words'] if w[0].startswith(f'{f}.{line}.') and expected[(f,line)] in w[3:6]]
    assert len(words)==1
    wx,wy,ex,ey=words[0][2]
    assert a<=wx<ex<=c and b<=wy<ey<=e,(x,words)
    y,t=offset[f]
    im=raw.crop((a-y,b-t,c-y,e-t))
    k=min(1.35,450/im.width,155/im.height)
    im=im.resize((round(im.width*k),round(im.height*k)),Image.Resampling.LANCZOS)
    j=(i-1)%2*475;l=(i-1)//2*210
    dr.text((j+15,l+6),f'{i:02d}  ({count})',fill='black',font=ImageFont.load_default(size=17))
    out.paste(im,(j+int((475-im.width)/2),l+32))
if len(sys.argv)>2:
    path=Path(sys.argv[2]); assert not path.exists()
    out.save(path)
    print(hashlib.sha256(path.read_bytes()).hexdigest())
print('4 coordinate/scan pairs verified; all 6 anonymous boxes contain their selected target')
