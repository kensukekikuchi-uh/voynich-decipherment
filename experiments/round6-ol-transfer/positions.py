"""Inventory before any cross-form associations. A "word" is an edition's unit only."""
from pathlib import Path
import sys
HERE6=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE6.parent/'round5-line-division'))
from textprep import *
@dataclass(frozen=True)
class Rec:
    doc:str
    side:str
    group:str
    locus:str
    index:int
    kind:str
    x:str
    left:str
    right:str
    neighbor_slots:str
    def block(self):return self.side,self.group
    def key(self):return self.locus+':'+str(self.index)
def extract(code,side,group,locus,p,terms,german):
    """Each item is (literal, role), role W=whole, P/X=ReF annotated split, ?=unknown.
    Do not silently close gaps. For S the index belongs to X (second piece).
    Neighbors flagged S/J are masked subsequently, by test.
    """
    cand={}
    for i,(w,tag)in enumerate(terms):
        if tag=='?':continue
        prior=terms[i-1][0]if i else None
        if prior==p:
            mode='S';start=i-1;x=w
            if german and not (tag=='X'and terms[i-1][1]=='P'):continue
            if not german and terms[i-1][1]!='W':continue
            if start and terms[start-1][0]==p:continue
        elif tag=='W':
            start=i
            if w.startswith(p):mode='J';x=w[len(p):]
            else:mode='B';x=w
        else:continue
        if len(x)<2 or x.startswith(p):continue
        cand[i]=(mode,x,start)
    for i,(mode,x,start)in cand.items():
        if start<1 or i+1>=len(terms):continue
        (l,tl),(r,tr)=terms[start-1],terms[i+1]
        if tl!='W'or tr!='W'or l==p:continue
        flags=''.join(cand[j][0]for j in (start-1,i+1) if j in cand and cand[j][0]!='B')
        yield Rec(code,side,group,locus,i+1,mode,x,l,r,flags)
def vm(D,name):
    meta=getgroups()
    for row in check(D/name,IVTFF[name]).read_text('latin1').splitlines():
        h=re.match(r'^<(f\d+[rv]\w*)>',row)
        if h:
            pg=h[1];side=re.search(r'\$L=([AB])\b',row)
            continue
        h=re.fullmatch(r'<(f\d+[rv]\w*)\.(\d+),.P0>\s*(.*)',row)
        if not h or not side or pg=='f116v':continue
        assert pg==h[1]
        g=meta[pg]['bifolium']
        if g=='M/5':continue
        plain=re.sub(r'<![^>]*>','',h[3]).replace('<%>','').replace('<$>','').strip()
        w=[(u,'W'if re.fullmatch('[a-z]+',u)else'?')for u in plain.split('.')]
        yield from extract(name,side[1],g,pg+'.'+h[2],'ol',w,False)
def ger(D,code):
    file=code+'.xml'
    doc=ET.parse(check(D/file,GERMAN[file]))
    leaves={};lins={};ends={};words=defaultdict(list)
    for t in doc.find('layoutinfo'):
        if t.tag=='page':
            f=t.get('no');face=f+t.get('side','')
            group=str(leaves.setdefault(f,len(leaves))//4)
        if t.tag=='line':
            nums=t.get('range').split('..');line=(face+'.'+t.get('id'),group)
            lins[nums[0]]=line;ends[line]=nums[-1]
    pos={}
    for t in doc.iter('token'):
        ts=t.get('trans','');pieces=t.findall('tok_dipl')
        written=[letters(d.get('utf',''))for d in pieces]
        expanded=[letters(d.get('utf',''))for d in t.findall('tok_anno')]
        items=[q for q in expanded if q]
        ok=all(written)and ''.join(written)!=''and items==[''.join(written)]and not set('|=').intersection(ts)
        tags='?'*len(pieces)
        if ok and len(pieces)==1 and '#'not in ts:tags='W'
        if ok and len(pieces)==2 and ts.count('#')==1 and written[0]=='dar':tags='PX'
        for t1,w,tag in zip(pieces,written,tags):
            ident=t1.get('id')
            if ident in lins:cur=lins[ident]
            pos[cur]=ident
            if w:words[cur].append((w,tag))
    assert pos==ends
    for (locus,g),words0 in words.items():
        yield from extract(code,code,g,locus,'dar',words0,True)
def get(D,code):return list(vm(D,code)if code.endswith('.txt')else ger(D,code))
CODES=['F292','F120','F167','F001','ZL3b-n.txt','IT2a-n.txt']
def allowed(r,target,source):
    # Drop any flank that would reveal another target. Across tests use separate masks.
    if r.kind==target:
        return target not in r.neighbor_slots
    if r.kind==source:
        return not (set(r.neighbor_slots)&({'S','J'}if source=='B'else{'S'}))
    return False
def groups(rr,target,source):
    trained=defaultdict(list);q=defaultdict(list);allrows=Counter()
    for r in rr:
        allrows[r.kind]+=1
        if not allowed(r,target,source):continue
        if r.kind==source:trained[r.side,r.x].append(r)
        if r.kind==target:q[r.block()].append(r)
    meta=Counter(target_initial=allrows[target],source_initial=allrows[source],target_after_mask=sum(map(len,q.values())),
                   source_after_mask=sum(map(len,trained.values())))
    out=[]
    for (side,g),query in sorted(q.items()):
        src={x:[a for a in trained[side,x]if a.group!=g] for x in sorted(set(r.x for r in query))}
        keep=[r for r in query if src[r.x]];src={x:rows for x,rows in src.items()if rows}
        meta['any_witness']+=len(keep)
        if len(src)<2:continue
        out.append((keep,src));meta['eligible']+=len(keep);meta['blocks']+=1
    return out,dict(meta)
if __name__=='__main__':
    for c in CODES:
        rr=get(Path(sys.argv[1]),c)
        for k in ['SJ','SB','JB']:
            r,meta=groups(rr,*k)
            print(c,k,list(meta.values()),max((len(a)for a,b in r),default=0))
