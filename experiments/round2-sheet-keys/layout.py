"""Fixed physical inventory from Layfield & Davis (2026), table 5. No plaintext values."""
from pathlib import Path
import json,re,hashlib,collections as C,sys,itertools
D=Path(__file__).resolve().parent
V=D.parent/'round2-variable'
if not V.exists():V=D.parent/'pfx'
sys.path.insert(0,str(V))
from image_units import take,sha,ALPH,write
from cipher import read
assert sha('ZL3b-n.txt')=='bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'
SHEETS={q:[(f'f{base+i}v',f'f{end-i}r')for i in range(n)]for q,base,end,n in [
    (1,1,8,4),(2,9,16,3),(3,17,24,4),(4,25,32,4),(5,33,40,4),(6,41,48,4),(7,49,56,4),
    (13,75,84,5),(20,103,116,6)]}
HEADS=set('dseayqoirlnmfpktgh')|{'ch','ck','ct','cp','cf'}
assert len(HEADS)==23
VOC=sorted(HEADS);alpha=dict(zip(VOC,ALPH))
def word(s):
    if s=='?':return None
    w=[];i=0
    while i<len(s):
        k=i+1+(s[i]=='c');u=s[i:k]
        if u not in alpha:return None
        w.append(alpha[u]);i=k
    out=''.join(w)
    assert ''.join(VOC[ALPH.index(c)]for c in out)==s
    return out
def metadata():
    out={}
    for line in Path('ZL3b-n.txt').read_text('latin-1').splitlines():
        m=re.match(r'^<([^>,.]+)>',line)
        if m:out[m[1]]=dict(re.findall(r'\$(\w)=([^ >]+)',line))
    return out
def material():
    z=C.defaultdict(list);old={(r.page,r.loc)for r in take()}
    for pg,j,t,ws in read():
        if t!='P0':continue
        words=tuple(word(w)for w in ws)
        if len(words)<3:continue
        z[pg].append((j,words,(pg,j)in old))
    return z
def segments(rows,missing=False):
    out=[]
    for i,ws,old in rows:
        if missing and old:continue
        for token in ' '.join(w or '' for w in ws[1:-1]).split():
            out.append(token)
    return out
def stats(rows):
    out=[]
    for missing in (False,True):
        words=segments(rows,missing)
        out+=(sum(map(len,words)),sum(max(0,len(w)-3)for w in words))
    return out
if __name__=='__main__':
    z=metadata();rows=material()
    for q,ls in SHEETS.items():
        for a,b in ls:
            assert (z[a]['Q'],z[a]['B'])==(z[b]['Q'],z[b]['B'])
            fields=lambda p:''.join(z[p].get(c,'?')for c in 'HIL')
            print(q,a,b,fields(a),fields(b),stats(rows[a]),stats(rows[b]))
