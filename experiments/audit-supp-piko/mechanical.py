from collections import Counter
from pathlib import Path
from hashlib import sha256
from html.parser import HTMLParser
import base64
import json
import re
import sys

# Literal left-to-right cell numbers from the bottom rows of calibrated pictures.
K49='ג ל נ ק ט ש ו פ מ ס צ י ח ע ב ד ה ת א ר ז כ'.split()
K50='ג ל נ א ט ש ו כ מ ד צ י ח ר ב ס ה ת פ ק ע ז'.split()
KS='ז מ ת ו נ ש ק ה ר ע ד ח ס א ל ב י כ פ צ ג ט'.split()
assert len(K49)==len(K50)==len(KS)==22 and set(K49)==set(K50)==set(KS)
BASE=''.join(sorted(K49))

class Interior(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.div=0;self.at=None;self.done=False;self.nodes=[];self.charts=[]
    def handle_starttag(self,tag,attrs):
        d=dict(attrs)
        if tag=='div':
            self.div+=1
            if 'permanent_entry_text' in d.get('class','').split() and not self.done:
                assert self.at is None
                self.at=self.div
        if tag=='img' and self.at is not None:
            src=d.get('src','')
            if src.startswith('data:image'):
                self.charts.append(sumhash(base64.b64decode(src.split(',',1)[1])))
    def handle_endtag(self,tag):
        if tag=='div':
            if self.div==self.at:self.at=None;self.done=True
            self.div-=1
    def handle_data(self,data):
        if self.at is not None:self.nodes.append(data)

def sumhash(x):
    if isinstance(x,str):x=x.encode()
    return sha256(x).hexdigest()

def article(d,n):
    p=Interior()
    p.feed((d/f'52piko{n}.htm').read_text(encoding='utf-8'))
    return p

def rows(d,n):
    nodes=article(d,n).nodes
    p=nodes.index('Hebrew')
    assert nodes.count('Hebrew')==1
    # Do not strip physical whitespace within an output node.
    tail=[x for x in nodes[p+1:] if x.strip()]
    assert all(set(a)<=set(K49)|{' ','\xa0'} for a in tail)
    return tail

def joined(a):
    return '\n'.join(a)+'\n'
def profile(a):
    s=joined(a)
    b=''.join(a)
    return dict(lines=len(a),letters=sum(c in K49 for c in b),words=sum(len(r.split()) for r in a),
        alphabet=len(set(b)&set(K49)),spaces=dict(Counter(c for c in b if c.isspace())),sha256=sumhash(s))
def map_from(a,b):
    assert [len(x)for x in a]==[len(t)for t in b]
    d={};r={}
    for x,y in zip(''.join(a),''.join(b)):
        if x.isspace() or y.isspace():
            assert x==y
        else:
            assert d.get(x,y)==y and r.get(y,x)==x
            d[x]=y;r[y]=x
    return d
def translate(a,d):
    return [''.join(d.get(c,c)for c in s)for s in a]

def frame(d,n):
    return [a.strip() for a in article(d,n).nodes if bool(re.fullmatch('[ 0-9,\xa0]{16,}',a.strip()))]

def pre(pub,work):
    # This module refuses to inspect or even accept the held output post in its input folder.
    assert not (pub/'52piko27.htm').exists()
    a,b,c=(rows(pub,n)for n in (25,28,26))
    rule=dict(zip(K49,K50))
    inferred=map_from(a,b)
    assert rule==inferred and len(inferred)==22 and translate(a,rule)==b
    bfit=translate(c,rule)
    sheet=frame(pub,20);assert sheet==frame(pub,22)
    numbers=[[int(i.strip() or '0') for i in s.split(',')]for s in sheet]
    posted22=[x for x in article(pub,22).nodes if re.search('[א-ת]',x)]
    assert len(posted22)==len(numbers)==2
    numeric=[]
    for s,actual in zip(numbers,posted22):
        pred=''.join(KS[z-1]if z else ' 'for z in s).ljust(26)
        assert pred==actual.replace('\n',' ')
        numeric.append(dict(cols=len(pred),positions_matching=26,padding=26-len(s),length_with_LF=len(actual)))
    out=dict(table_images={i:article(pub,i).charts for i in (20,22,25,26,28)},
        observed={i:profile(t) for i,t in [(25,a),(28,b),(26,c)]},
        mechanical_22=numeric,recto_rule_cardinality=len(inferred),
        verso_pre_open_forecast=profile(bfit),
        per_row_sha=[sumhash(x)for x in bfit],
        recto_positions_changed=sum(x!=y for x,y in zip(''.join(a),''.join(b))),
        expected_target_access='not present in named input directory; hash freeze precedes second program mode')
    (work/'candidate.txt').write_text(joined(bfit),encoding='utf-8',newline='')
    (work/'PHASE-1.json').write_text(json.dumps(out,indent=2,ensure_ascii=False,sort_keys=True)+'\n')
    print('predicted held row bundle',out['verso_pre_open_forecast'])
def post(pub,work,unopened):
    target=rows(unopened,27)
    base=rows(pub,26)
    frozen=json.loads((work/'PHASE-1.json').read_text())
    expect=frozen['verso_pre_open_forecast']['sha256']
    assert sumhash((work/'candidate.txt').read_bytes())==expect
    assert sumhash(joined(target))==expect
    assert frozen['per_row_sha']==[sumhash(x)for x in target]
    both=map_from(base,target)
    assert both==dict(zip(K49,K50))
    try: map_from(base,[x[::-1] for x in target]); raise RuntimeError('negative control passed')
    except AssertionError: pass
    out=dict(actual=profile(target),matches=len(target),alphabet_relabels=sum(i!=j for i,j in both.items()),
        positions_changed=sum(i!=j for i,j in zip(''.join(base),''.join(target))),
        total_codepoint_matches_including_whitespace=sum(len(x)for x in target),
        exact_compatible_keys=1,target_file_sha=sumhash((unopened/'52piko27.htm').read_bytes()),
        nonblind_replay=True)
    (work/'PHASE-2.json').write_text(json.dumps(out,indent=2,ensure_ascii=False,sort_keys=True)+'\n')
    print(out)
if __name__=='__main__':
    p,w=map(Path,sys.argv[2:4])
    if sys.argv[1]=='pre':pre(p,w)
    elif sys.argv[1]=='post':post(p,w,Path(sys.argv[4]))
