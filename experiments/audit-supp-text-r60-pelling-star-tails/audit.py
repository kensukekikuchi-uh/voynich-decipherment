import argparse
import csv
from collections import Counter
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import json
import re

AUTHOR='f73d4254639f052eda440877c0f245db0ea53128ed9d493a7ae15a1f191c91d1'
R3='7f6ab29bcdd758aedaec4e45cc9e356b6e1253ae1a39decc3467662874c4f3f6'
MANIFEST='d6289522caaab56dd2c0799bf4acc0f4d5368944408db7734f9eb684c60e3fd5'

def pinned(file,dig):
    b=file.read_bytes()
    assert sha256(b).hexdigest()==dig,file
    return b

class QuoteText(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.buffer=None
        self.blocks=[]
    def handle_starttag(self,tag,attrs):
        if tag=='blockquote':
            assert self.buffer is None
            self.buffer=[]
        elif tag in ('br','p') and self.buffer is not None:
            self.buffer.append('\n')
    def handle_endtag(self,tag):
        if tag=='blockquote':
            self.blocks.append(''.join(self.buffer or []))
            self.buffer=None
        elif tag=='p' and self.buffer is not None:
            self.buffer.append('\n')
    def handle_startendtag(self,tag,attrs):
        self.handle_starttag(tag,attrs)
    def handle_data(self,s):
        if self.buffer is not None:
            self.buffer.append(s)

def main():
    p=argparse.ArgumentParser()
    p.add_argument('round60',type=Path)
    p.add_argument('margins',type=Path)
    p.add_argument('author',type=Path)
    a=p.parse_args()
    manifest=pinned(a.round60/'SHA256SUMS',MANIFEST).decode().splitlines()
    for l in manifest:
        d,f=l.split(maxsplit=1)
        pinned(a.round60/f,d)
    assert len(manifest)==13
    print('original manifest: 13/13 checksums verified')
    r=QuoteText()
    r.feed(pinned(a.author,AUTHOR).decode())
    blocks=[b for b in r.blocks if 'f103r 0 + 19' in b and 'f116r 0 + 10' in b]
    assert len(blocks)==1
    pub={}
    for line in blocks[0].splitlines():
        x=re.fullmatch(r'\s*(f\d+[rv]) (\d+)(?: \+ (\d+))?(?: \([^)]*\))?\s*',line)
        if x:
            assert x[1] not in pub
            pub[x[1]]=(int(x[2]),int(x[3] or '0'))
    margins=json.loads(pinned(a.margins,R3))
    assert set(pub)==set(margins) and len(pub)==23,len(pub)
    cols=tuple(sum(v[i] for v in pub.values()) for i in range(2))
    different={k:(sum(pub[k]),len(margins[k])) for k in pub if sum(pub[k])!=len(margins[k])}
    print('extant faces | author tailed | author other | author total | R3 contours')
    print(len(pub),*cols,sum(cols),sum(len(l) for l in margins.values()))
    print('count differences:',different)
    assert cols==(264,59) and different=={'f106r':(15,16)} and 264+59+1==324
    c=json.loads((a.round60/'cases.json').read_bytes())
    with (a.round60/'READINGS.tsv').open(encoding='utf-8',newline='') as f:
        obs=list(csv.DictReader(f,delimiter='\t'))
    assert len(obs)==len(c['held'])==16
    faces={}
    for x,y in zip(obs,c['held']):
        k=x['folio']
        n=int(x['ordinal'])
        assert (k,n)==(y['folio'],int(y['mark']))
        faces.setdefault(k,[]).append(n)
    for k in sorted(faces):
        N=len(margins[k])
        assert sorted(faces[k])==[2,N//3+1,2*N//3+1,N-1]
        print('held',k,sorted(faces[k]),'source categories',pub[k])
    print('held-face author categories, all marks on those four faces:',sum(pub[k][0] for k in faces),sum(pub[k][1] for k in faces))
    expected=[Counter({('1','1'):15,('?','1'):1}),
              Counter({('1','0'):8,('1','?'):4,('?','0'):2,('?','?'):2}),
              Counter({('0','0'):16})]
    for j,axis in enumerate('TBD'):
        res=Counter((x['S'][j],x['T'][j]) for x in obs)
        assert res==expected[j]
        print('masked S,T',axis,sorted(res.items()))
    print('training/objection frames (separate):',len(c['training']),len(c['objections']))
if __name__=='__main__': main()
