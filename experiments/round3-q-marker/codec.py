"""A one-state randomized q-marker transducer, with a lossless escape.
No character value is assigned. Markers are part of the inverse; they are not free deletion.
"""
from pathlib import Path
import hashlib,os,sys,json,re,math,random,itertools
from collections import Counter,defaultdict
from dataclasses import dataclass,replace
D=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('VM_ROOT',D.parent))
SRC={'ZL':('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
    'IT':('structure/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
    'RF':('structure/RF1b-e.txt','e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782')}
def sha(data):return hashlib.sha256(data).hexdigest()
def dump(data,path):return (D/path).write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
def encode(plain,bit):
    if plain.startswith('o'):
        assert bit in (0,1)
        return 'q'*bit+plain
    assert bit is None
    if re.match('q+o',plain):return 'q'+plain
    return plain
def decode(word):
    if word.startswith('o'):return word,0
    if word.startswith('qo'):return word[1:],1
    if re.match('qq+o',word):return word[1:],None
    return word,None
def check():
    cnt=0
    for n in range(1,8):
        for letters in itertools.product('oqx',repeat=n):
            w=''.join(letters)
            for bit in ((0,1) if w.startswith('o')else(None,)):
                token=encode(w,bit);assert decode(token)==(w,bit) and token[-1]==w[-1]
                cnt+=1
            assert encode(*decode(w))==w
    return cnt
@dataclass(frozen=True)
class Line:
    page:str;no:int;sheet:str;hand:str;words:tuple;marks:tuple
    @property
    def block(self):return self.sheet[0]if self.sheet[0] in ('M','T')else 'O'
@dataclass(frozen=True)
class Obs:
    page:str;no:int;sheet:str;hand:str;j:int;a:str;x:str;base:str;bit:int
    @property
    def block(self):return self.sheet[0]if self.sheet[0] in ('M','T')else 'O'
def read(which):
    f,key=SRC[which];source=(ROOT/f).read_bytes();assert sha(source)==key
    out=[];seen=set()
    for l in source.decode('latin1').splitlines():
        head=re.match(r'^<([^,.>]+)>',l)
        if head:
            tags=dict(re.findall(r'\$(\w)=([^ >]+)',l))
            group=tags['Q']+'/'+tags['B'];hand=tags.get('H','?')
        m=re.search(r'<@H=(.)>',l)
        if m:hand=m[1]
        m=re.match(r'^<([^.>]+)\.(\d+),.P0>\s*(.*)',l)
        if not m:continue
        page,n,s=m.groups();n=int(n);assert (page,n)not in seen
        seen.add((page,n))
        s=re.sub('<[^>]*>','',s.replace('<->','|').replace('<~>','?')).strip()
        cells=re.split('([.|])',s);w=tuple(t if re.fullmatch('[a-z]+',t)else ''for t in cells[::2])
        out.append(Line(page,n,group,hand,w,tuple(cells[1::2])))
    return out
def entries(lines):
    events=[];counts=defaultdict(Counter);buckets=defaultdict(list)
    for l in lines:
        stats=counts[l.block];stats['rows']+=1;stats['slots']+=len(l.words)
        for i,(u,v) in enumerate(zip(l.words,l.words[1:])):
            if l.marks[i]!='.'or not u or not v:continue
            p,bit=decode(v);assert encode(p,bit)==v and p[-1]==v[-1]
            stats['processed']+=1
            if bit is None:
                stats['escaped']+=int(p!=v);continue
            x=p[1:2]or '#'
            events.append(Obs(l.page,l.no,l.sheet,l.hand,i+2,u[-1],x,p,bit))
            stats['eligible']+=1
            buckets[l.block].append(f'{l.page}.{l.no}.{i+2}')
    info={k:dict(c,indices=sha(','.join(buckets[k]).encode())) for k,c in counts.items()}
    return events,info
if __name__=='__main__':
    print('Round trips',check())
    out={}
    for tag in SRC:
        z,out[tag]=entries(read(tag));print(tag,{k:s['eligible']for k,s in out[tag].items()})
    dump(out,'slots.json')
