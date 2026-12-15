#!/usr/bin/env python3
"""Exact digit chart test. No NLP model, imputation, training, or local key fitting."""
import collections,functools,hashlib,itertools,json,os,re,sys
from pathlib import Path
import numpy as np
from register import project,DIG

root=Path(os.environ.get('VM_ROOT','..'))
def filehash(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
sources={'ZL':(root/'ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
         'IT':(root/'structure'/'IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5')}
digits='123456789'
m0=dict(o='1',m='2',r='12',i='3',e='3',t='3',k='3',f='3',l='4',a='5',n='6',ch='7',sh='7',s='7',d='8',y='9')
# Rows from D'Imperio fig 26: IDs 1..10. Cipher alternatives read from witness
# files, not filled from the desired Latin. '*' below is a printed Latin
# uncertainty. C/Y stacked alternatives are recorded as a set, not two cells.
# Row 1 is not forced to fit a modern minim segmentation.
anchors=[
 (1,'5','pepperqu**oqus',[3,8,9,10]),
 (2,'1','papavayjs',[4,5]),
 (3,'3','vlcer',[1,4]),
 (4,'2','papercus',[4,6]),
 (5,'4','palevus',[5]),
 (6,'6','vreva',[4]),
 (7,'7','paspa**',[6,7]),
 (8,'8','paclus',[]),
 (9,'9+10','pjperhelac',[10]),
 (10,'11','galer',[])]
read_s=['sarchard?aiindy','chosaroshol','otear','sochorcphy','chopary','oraro','chalsain','soity','sasamdakocth','sopa?']
read_t=['sarchard?aiindy','chosaroshol','otear','sochorcfhy','chofary','oraro','chalsain','soity','sasamdakocth','zofam']
def goals(i,w):
    if w.endswith('us'):w=w[:-2]+'z'  # terminal US and z both explicitly 9
    ds=[DIG[ord(a)-97] if a!='*' else digits for a in w]
    if i in (4,9):ds[{4:5,9:9}[i]]='37'
    if i==3:ds[3]='15'
    return tuple(ds)
def atoms(w):return tuple(re.findall('c[tfpk]h|[cs]h|.',w))
def decode(w,relax=False,strict=False):
    out=[]
    for a in atoms(w):
        if a=='r' and strict:out.append('2')
        elif a in m0:out.append(m0[a])
        elif relax:out.append(digits)
        else:return
    return tuple(out)
def load():
    reg=json.loads(Path('register.json').read_text())
    assert filehash('register.json')=='75c252e3adba69857dc8a5c4c62780b73caf1e8b6389651dbf8fa0d7b9dcbeb3'
    d={}
    for ed,(p,h) in sources.items():
        assert filehash(p)==h,(ed,filehash(p))
        rows={}
        for s in p.read_text(encoding='latin1').splitlines():
            z=re.match(r'^<(f(?:99|10[012])[rv][12]?\.\d+),.Lf>\s*(.*)',s)
            if z:
                k,a=z.groups()
                assert k not in rows
                rows[k]=re.sub(r'<![^>]*>|<[%$]>','',a).strip()
        d[ed]=rows
    return reg,d
def brackets(w):
    z=re.search(r'\[([a-z]+):([a-z]+)\]',w)
    if not z:return [w]
    return [s for val in z.groups() for s in brackets(w[:z.start()]+val+w[z.end():])]
def training(d):
    detail={}
    for ed in ('S','T','ZL','IT'):
        arr=[]
        for ix,locus,w,flags in anchors:
            if ed in ('S','T'):wv=[(read_s if ed=='S' else read_t)[ix-1]]
            else:wv=brackets(''.join(d[ed]['f100r.'+jj] for jj in locus.split('+')))
            if ix==1:
                arr.append(dict(i=ix,locus=locus,carrier=wv,reason='printed question/minim segmentation unresolved',status='unscored'))
                continue
            g=goals(ix,w)
            for c in wv:
                assert re.fullmatch('[a-z?]+',c),(ed,c)
                aa=atoms(c)
                a=decode(c,True)
                assert len(g)==len(a),(ed,c,aa,g)
                mismatch=[j+1 for j,(x,y) in enumerate(zip(a,g)) if not set(x).intersection(y)]
                unassigned=[j+1 for j,y in enumerate(a) if y==digits]
                latin_missing=[j+1 for j,y in enumerate(g) if y==digits]
                need=collections.defaultdict(lambda:set(digits))
                for unit,cover,y in zip(aa,a,g):need[unit]&=set(y).intersection(cover)
                conflict=sorted(k for k,t in need.items() if not t)
                arr.append(dict(i=ix,locus=locus,carrier=c,atoms=aa,cipher=a,latin=g,uncertainLatin=flags,
                    mismatch=mismatch,missingGlyph=unassigned,latinMissing=latin_missing,
                    incompatInOneFixedTable=conflict,
                    status='mismatch' if mismatch else 'incomplete' if unassigned or latin_missing else 'compatible',
                    fits_one_per_EVA=not conflict))
        detail[ed]=arr
    return detail

# Use one bit for each of 9! digit permutations: bit 0 = identity.
# A cell constraint is a set of acceptable digits. No unaccounted per-row
# permutations: the same bit index is ORed across spellings and counted over
# all caption rows. This also retains ties and all-match consequences.
class Universe:
    def __init__(self):
        self.u=np.array(list(itertools.permutations(range(1,10))),dtype=np.uint8)
        self.n=len(self.u);self.every=(1<<self.n)-1
        assert tuple(self.u[0])==tuple(range(1,10))
        self.masks={(str(j+1),str(i)):int.from_bytes(np.packbits(self.u[:,j]==i,bitorder='little').tobytes(),'little') for j in range(9) for i in range(1,10)}
    @functools.lru_cache(None)
    def ok(self,d,a):
        if a==digits:return self.every
        return sum(self.masks[d,t] for t in a) # mutually exclusive
    def match(self,word,mask):
        if len(word)!=len(mask):return 0
        valid=self.every
        for x,y in zip(word,mask):
            valid &= self.ok(x,y)
            if not valid:break
        return valid
    def vec(self,mask):return np.unpackbits(np.frombuffer(mask.to_bytes(self.n//8,'little'),dtype='u1'),bitorder='little')
    def summarize(self,count):
        hist=np.bincount(count)
        win=int(count.max());v=int(count[0])
        return dict(proposed=v,maximum=win,better=int((count>v).sum()),ties=int((count==v).sum()),atLeast=int((count>=v).sum()),keyCount=int(len(count)),
            histogram={int(i):int(n) for i,n in enumerate(hist) if n},maxTie=int((count==win).sum()),
            lexFirstMax=''.join(map(str,self.u[int(count.argmax())])))
    def score(self,rows,reg,alt=False,aligned=False):
        lookup=collections.defaultdict(list)
        for r in reg:
            lookup[len(r['H'])].append((r['id'],r['H']))
            if alt and r['H_us']:lookup[len(r['H'])+1].append((r['id'],r['H'][:-1]+'84'))
        count=np.zeros(self.n,dtype=np.int16)
        hits={}
        for key,mask in rows.items():
            v=0;h=[]
            for idx,word in lookup[len(mask)]:
                if aligned and idx!=key:continue
                a=self.match(word,mask)
                if a&1:h.append(idx)
                assert (a&1)==all(x in ds for x,ds in zip(word,mask))
                v|=a
            if h:hits[key]=sorted(set(h))
            if v:count+=self.vec(v)
        assert count[0]==len(hits)
        return dict(n=len(rows),hits=hits,**self.summarize(count))
def consensus(d):
    common={k:v for k,v in d['ZL'].items() if k in d['IT'] and d['IT'][k]==v}
    return {'same':common,'ZL':d['ZL'],'IT':d['IT']}
def cards(rows,mode,verso=False):
    counts=collections.Counter();obs={};meta={}
    for k,w in rows.items():
        if k.startswith('f100r.') or (verso and not k.startswith('f100v.')):continue
        if not re.fullmatch('[a-z]+',w):counts['non_single_or_uncertain']+=1;continue
        if not 4<=len(atoms(w))<=12:counts['length']+=1;continue
        a=decode(w,relax=mode=='wide',strict=mode=='strict')
        if not a:counts['unassigned']+=1;continue
        obs[k]=a
        meta[k]=dict(eva=w,possible=a)
    return obs,dict(excluded=dict(counts),n=len(obs),nUnique=len({q['eva'] for q in meta.values()}),nUnknown=sum(digits in c for c in obs.values()),
        length=dict(collections.Counter(len(c) for c in obs.values())),examples=meta)
def matched(obs,reg,alt=False):
    # Carrier preserving exactly the same row lengths and unknown positions;
    # encode peers with true key. Select deterministic cyclic headwords.
    lookup=collections.defaultdict(list)
    for r in reg:lookup[len(r['H'])].append((r['id'],r['H']))
    chosen={};covered={};un={};j=collections.Counter()
    for key,mask in obs.items():
        n=len(mask)
        if not lookup[n]:un[key]=n;continue
        idx,s=lookup[n][j[n]%len(lookup[n])];j[n]+=1
        chosen[key]=idx
        a=''.join('q' if m==digits else {'1':'o','2':'m','3':'etkf'[(h+idx)%4],'4':'l','5':'a','6':'n','7':['ch','sh','s'][(h+idx)%3],'8':'d','9':'y'}[x] for h,(m,x) in enumerate(zip(mask,s)))
        rec=decode(a,relax=alt)
        assert rec is not None and len(rec)==n and all(x in r for x,r in zip(s,rec))
        covered[key]=rec
    return covered,dict(donors=chosen,noEqualLength=un)
def test(u,reg,d):
    aligned={r['id']:tuple(r['T']) for r in reg}
    hist=dict(orthographic=sum(r['same'] for r in reg),aligned=u.score(aligned,reg,aligned=True),lookup=u.score(aligned,reg))
    apps={};ledger={};controls={}
    for ed,rows in consensus(d).items():
        for mode in ('primary','strict','wide'):
            for vs in (False,True):
                key=ed+'_'+mode+('_f100v' if vs else '_non100r')
                obs,log=cards(rows,mode,vs)
                ledger[key]=log
                apps[key]=u.score(obs,reg,mode=='wide')
                if ed=='same' and mode!='strict':
                    ws,m=matched(obs,reg,mode=='wide')
                    result=u.score(ws,reg,mode=='wide')
                    assert result['n']==result['proposed'] and all(i in result['hits'][k] for k,i in m['donors'].items())
                    controls[key]={**m,**result}
    check=sum(1 for a in d['ZL'] if not a.startswith('f100r.'));check2=sum(1 for a in d['IT'] if not a.startswith('f100r.'))
    return dict(calibration=training(d),reference=hist,artificial=controls,projections=apps,ledger=ledger,
        total={'ZL':check,'IT':check2,'agree':sum(not a.startswith('f100r.') for a in consensus(d)['same'])})
def toy(u):
    # Exhaustive independent scalar check on every whole key, including ambiguity.
    f=['1113','2318','7134','5987','9486','5761']
    ms=['1134','2138','5137','7145']
    reg=[dict(id=i+1,H=s) for i,s in enumerate(f)]
    rows={i:tuple('12' if a=='1' else digits if a=='8' else a for a in s) for i,s in enumerate(ms)}
    a=u.score(rows,reg)
    h=collections.Counter()
    for p in itertools.permutations(digits):
        h[sum(any(all(p[int(d)-1] in c for d,c in zip(word,m)) for word in f) for m in rows.values())]+=1
    assert a['histogram']==dict(h)
    return dict(n=362880,histogram=dict(h))
if __name__=='__main__':
    reg,d=load()
    if '--train' in sys.argv:
        for k,L in training(d).items():
            print(k,[(q['i'],q['status'],q.get('mismatch'),q.get('incompatInOneFixedTable')) for q in L])
        sys.exit()
    u=Universe()
    r=test(u,reg,d)
    r['toy']=toy(u)
    data=json.dumps(r,sort_keys=True,indent=1,ensure_ascii=False)+'\n'
    if '--check' in sys.argv:assert data==Path('results.json').read_text()
    else:Path('results.json').write_text(data)
    print(r['total'])
    for section in ('reference','projections','artificial'):
        for key,record in r[section].items():
            if isinstance(record,dict):print(section,key,*[record[q] for q in ['n','proposed','maximum','atLeast','maxTie']],record['hits'] if section=='projections' else '')
    print(hashlib.sha256(data.encode()).hexdigest())

