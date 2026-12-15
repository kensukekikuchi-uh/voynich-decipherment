"""Extract paired glyph observations for directional prediction, not space detection.
All indices come from the frozen Structure analysis. No extraction parameter depends on labels
of translated text or on predictive scores. The glyph pair is an EVA pair, not a phoneme.
"""
from pathlib import Path
import os,re,hashlib,json
import numpy as np
from collections import Counter,defaultdict
D=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('VM_ROOT',D.parent))
Z=ROOT/'ZL3b-n.txt'
XY=ROOT/'round2-units'/'ink_features.npz'
PILOT='f1r f76r f111r'.split()
HELD='f7r f84r f113v f23r f75r f104v f42v f80r f108r f56v f78v f106v f66r f48v f69r'.split()
def sha(b):return hashlib.sha256(b).hexdigest()
def dump(x,name):return (D/name).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
def givens():
    assert sha(Z.read_bytes())=='bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'
    assert sha(XY.read_bytes())=='29ed5e2c3d9064f05d46586a609f4b20d216505f11242557b7d097e007c83ed7'
    sheet={};lines={}
    for l in Z.read_text('latin1').splitlines():
        m=re.match(r'^<([^,.>]+)>',l)
        if m:
            props=dict(re.findall(r'\$(\w)=([^ >]+)',l));sheet[m[1]]=props['Q']+'/'+props['B']
        m=re.match(r'^<([^.>]+)\.(\d+),.P0>\s*(.*)',l)
        if m:
            page,row,txt=m.groups()
            txt=re.sub(r'<[^>]*>','',txt.replace('<->','|').replace('<~>','?')).strip()
            lines[page,int(row)]=re.split('[.|]',txt)
    test=set(sheet[p]for p in PILOT+HELD)
    a=np.load(XY,allow_pickle=False)['points']
    assert set(a['page'][a['raw_gap']>=0])==set(PILOT+HELD)
    assert len(test)==15
    return a,sheet,lines,test
def build():
    a,sheet,lines,test=givens()
    exterior=set();interior=set();rows=[]
    for i,t in enumerate(a):
        if t['zl']==t['it']==t['rf']==1:exterior.add((t['page'],t['no'],t['word']))
        if t['zl']==t['it']==t['rf']==0:interior.add((t['page'],t['no'],t['word'],t['j']))
    def wordfull(p,l,k,w):
        return (p,l,k-1) in exterior and (p,l,k) in exterior and all((p,l,k,h)in interior for h in range(len(w)-1))
    for i,t in enumerate(a):
        p=str(t['page']);f=sheet[p];train=f not in test
        if not train and not (p in HELD and t['raw_gap']>=0 and t['dice']>=.7):continue
        l,k,j,flag=map(int,[t['no'],t['word'],t['j'],t['zl']])
        line=lines[p,l];w=line[k-1]; g=str(t['pair'])
        if not re.fullmatch('[a-z]{2}',g):continue
        raw,dark,light=[float(t[m+'_gap']) for m in ('raw','dark','light')]
        clear=min(raw,dark,light)>=.75 and max(int(t[m+'_bridge'])for m in ('raw','dark','light'))==0
        exact=False
        if flag==1 and (p,l,k) in exterior and re.fullmatch('[a-z]+',w) and k<len(line) and re.fullmatch('[a-z]+',line[k]):
            assert j==len(w)-1 and g==w[-1]+line[k][0]
            category='space'if train else 'wide'if clear else 'other_space'
            exact=wordfull(p,l,k,w) and wordfull(p,l,k+1,line[k])
        elif flag==2 and not train and re.fullmatch('[a-z]+,[a-z]+',w) and t['it'] in (0,1)and t['rf']in(0,1):
            assert w[j+1]==',' and w[j]+w[j+2]==g
            category='comma'
        elif flag==0 and re.fullmatch('[a-z]{2,}',w) and wordfull(p,l,k,w):
            # One index per exact interior token, chosen before seeing the letters.
            ix=int(sha(f'edge-v1|{p}|{l}|{k}'.encode()),16)%(len(w)-1)
            if j!=ix:continue
            assert g==w[ix:ix+2]
            exact=True;category='inside'
        else: continue
        if train:
            assert p not in PILOT+HELD
        elif category=='inside' and max(raw,dark,light)>=.525:continue
        if train:band=-1
        else:band=sum(int(raw>=th)for th in (.525,.75,1.,1.5))
        loc=min(2,int(3*(k-.5)/len(line)))
        rows.append(dict(i=i,train=train,sheet=f,page=p,no=l,k=k,loc=loc,j=j,band=band,kind=category,g=g,exact=exact,
            interior=k>1 and k+int(flag==1)<len(line),whole=bool(t['whole']and t['rfwhole']),strong=bool(clear and min(raw,dark,light)>=1.),
            it=int(t['it']),rf=int(t['rf']),h=float(t['h']),gap=raw))
    return rows
def index(rows):
    grouped=defaultdict(list)
    for r in rows:grouped[('train.'if r['train']else 'test.')+r['kind']].append(r)
    return {k:dict(n=len(g),pages=len(set(r['page']for r in g)),sheets=len(set(r['sheet']for r in g)),
        bypage=dict(Counter(r['page']for r in g)),exact=sum(int(r['exact'])for r in g),whole=sum(int(r['whole'])for r in g),
        interior=sum(int(r['interior'])for r in g),strong=sum(int(r['strong'])for r in g),hash=sha(','.join(str(r['i'])for r in g).encode()))
            for k,g in grouped.items()}
if __name__=='__main__':
    rows=build();ix=index(rows);dump(ix,'index.json')
    print(sha((D/'index.json').read_bytes()))
    print({k:{q:v for q,v in d.items()if q not in ('bypage','hash')}for k,d in ix.items()})
