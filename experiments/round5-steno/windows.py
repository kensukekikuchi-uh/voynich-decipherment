from __future__ import annotations
import collections,os,sys,re,json,itertools,hashlib,unicodedata as U,xml.etree.ElementTree as ET
from pathlib import Path
from decode import hc,ro,signs,ABC
D=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('VM_ROOT',D.parent))
X=ROOT/'round4-word-coarsening'
assert hc((X/'donors.py').read_bytes())=='15a437a6cde6fd092b3c878e1be7647c070cca2c2561175ce981fa67284a663a'
sys.path.insert(0,str(X))
import donors as d
from codec import SRC
VERIFIED=hc((D/'verification.json').read_bytes())
assert VERIFIED=='402cfe14e140844ebcaa6757c80ffa3a76510cd69ca90a05cf0f1731aebc8a34'
v=json.loads((D/'verification.json').read_text())
assert v['arms']['visible']['passes']
s=signs()
assert (s['lengths'],s['lenKnown'],s['K'],s['K2'])==([514,118],[493,112],28,18)
s1=''.join((D/'PASINI.txt').read_text().split())
m1=''.join(str(int(c!='?')) for c in s1)
m2=''.join(str(int(x==y and x>0))for x,y in zip(*(sum(r,[])for r in ro())))
assert (m1.count('1'),m2.count('1'))==(493,112)
masksets={'full':('1'*514,'1'*118),'sameUnknowns':(m1,m2),'knownOnly':('1'*493,'1'*112)}
def postings(text):
    # raw sign IDs; order by Python lexicographic repr (no frequency-based sorting)
    alpha=sorted(set(text))
    g={c:bytearray((len(text)+7)//8)for c in alpha}
    for i,c in enumerate(text):g[c][i>>3]|=1<<(i&7)
    return alpha,[int.from_bytes(g[c],'little')for c in alpha]
def join(x,y,d):
    a,b=x;r,s=y;r>>=d;s>>=d
    return (a|r,b|s|(a&r))
def support(g,mask,n):
    seg=[(m.start(),len(m[0]))for m in re.finditer('1+',mask)]
    limit=(1<<(n-len(mask)+1))-1
    bins=[[],[]]
    for h in g:
        memo={1:(h,0)}
        def calc(m):
            if m not in memo:
                l=m//2
                memo[m]=join(calc(l),calc(m-l),l)
            return memo[m]
        ans=(0,0)
        for i,m in seg:ans=join(ans,calc(m),i)
        for k,j in enumerate(ans):bins[k].append(j&limit)
    return bins
def hist(gA,gB,a,n,k):
    # bit t of v is 1 iff the sign meets the per-window count on BOTH sides of offset t.
    mask=(1<<n)-1
    bins={0:mask}
    for x,y in zip(gA,gB):
        both=(x&(y>>a))&mask
        if not both:continue
        new=collections.defaultdict(int)
        for c,slot in bins.items():
            if slot&both:new[c+1]|=slot&both
            if slot&~both:new[c]|=slot&~both
        bins=dict(new)
    tab={j:b.bit_count() for j,b in bins.items()}
    assert sum(tab.values())==n
    top=max(tab);v=bins[top]
    return dict(n=n,maximum=top,firstMax=(v&-v).bit_length()-1,passes=sum(c for j,c in tab.items()if j>=k),hist=tab)
def unique(g,n):
    # Compress all start slots with the EXACT same sign set to their extreme positions.
    events=collections.defaultdict(int)
    for j,col in enumerate(g):
        z=(col^(col<<1))&((1<<n)-1)
        while z:
            bit=z&-z;events[bit.bit_length()-1]^=1<<j;z^=bit
    entries={};current=0;off=0
    for lo,delta in sorted(events.items()):
        if off<lo:entries[current]=(entries.get(current,(off,))[0],lo-1)
        current^=delta;off=lo
    if off<n:entries[current]=(entries.get(current,(off,))[0],n-1)
    return sorted(((k.bit_count(),k,l,r)for k,(l,r)in entries.items()),reverse=True)
def maximum(gA,gB,a,b,t,k,base):
    # A and B can be arbitrarily far apart, either order. Exactly iff
    # first A can end before last B, or first B can end before last A.
    A=unique(gA,t-a+1);B=unique(gB,t-b+1)
    best=base['maximum'];x0=base['firstMax'];pair=[x0,x0+a]
    for j,y,l,r in B:
        if j<=best:break
        for d,x,m,n in A:
            if d<=best or j<=best:break
            value=(x&y).bit_count()
            if value<=best:continue
            if m+a<=r:pair=[m,r];best=value
            elif l+b<=n:pair=[n,l];best=value
    return dict(maximum=best,floorNewTypes=max(0,k-best),exampleStarts=pair,uniqueSets=[len(A),len(B)],oneSideMax=[A[0][0],B[0][0]])
def observed(text,pa,pb,x,y):
    return collections.Counter(c for c,t in zip(text[x:x+len(pa)],pa)if t=='1')&collections.Counter(c for c,t in zip(text[y:y+len(pb)],pb)if t=='1')
def measure(text,ma,mb,any_pair=True):
    alpha,g=postings(text)
    n=len(text);a,b=len(ma),len(mb);count=n-a-b+1
    assert count>0
    aa=support(g,ma,n);bb=support(g,mb,n)
    result={}
    for j,k in enumerate((s['K'],s['K2'])):
        a0,b0=aa[j],bb[j];r=hist(a0,b0,a,count,k)
        slot=dict(longFirst=r,shortFirst=hist(b0,a0,b,count,k))
        if any_pair:
            z=slot['disjoint']=maximum(a0,b0,a,b,n,k,r)
            x,y=z['exampleStarts']
            assert 0<=x<=n-a and 0<=y<=n-b and (x+a<=y or y+b<=x)
            assert sum(c>=j+1 for c in observed(text,ma,mb,x,y).values())==z['maximum']
            assert z['maximum']>=max(r['maximum'],slot['shortFirst']['maximum'])
            z['shared']=sorted(c for c,v in observed(text,ma,mb,x,y).items() if v>=j+1)
        result[('once','twice')[j]]=slot
    return result
def toy():
    tests=0
    for n in [6,7,8]:
        for text in itertools.product('ab',repeat=n):
            if text[0]!='a':continue
            for ma,mb in [('111','11'),('101','01'),('0110','11'),('011','10')]:
                a,b=len(ma),len(mb)
                r=measure(text,ma,mb)
                for j,flag in enumerate(('once','twice')):
                    hand={};best=0
                    for i in range(n-a+1):
                        for h in range(n-b+1):
                            if i+a<=h or h+b<=i:
                                hand[i,h]=sum(x>j for x in observed(text,ma,mb,i,h).values())
                                best=max(best,hand[i,h])
                    assert best==r[flag]['disjoint']['maximum']
                    for key,ab in [('longFirst',True),('shortFirst',False)]:
                        counts=collections.Counter(hand[i,i+a]if ab else hand[i+b,i]for i in range(n-a-b+1))
                        assert counts==r[flag][key]['hist']
                tests+=1
    return tests
def check_vm(tag,block):
    file,h=SRC[tag];data=(ROOT/file).read_bytes()
    assert hc(data)==h
    strict=[l for l in d.read(tag)if l.block==block and not d.lower(l)]
    ids=[(l.page,l.no)for l in strict]
    keep=set(ids)
    words=[t for l in strict for t in l.words if t]
    bound=lambda w:re.sub(r'^qo(?=[a-z])','Q',w).replace('ch','C').replace('sh','S')
    base=list(''.join(words));shape=list(''.join(map(bound,words)))
    extended=[];stress=[];seen=[];lost=0
    for l in data.decode('latin1').splitlines():
        m=re.match(r'^<([^.>]+)\.(\d+),.P0>\s*(.*)',l)
        if not m:continue
        loc=m[1],int(m[2])
        if loc not in keep:continue
        seen.append(loc)
        body=re.sub('<[^>]*>','',m[3].replace('<->','|').replace('<~>','?')).strip()
        for word in re.split(r'[.|]',body):
            if not word:continue
            tokens=re.findall(r'\{[^{}\[\],?]+\}|@\d+;|[a-z]',word)
            if ''.join(tokens)!=word:
                lost+=1
                continue
            extended+=tokens
            special=re.findall(r'\{[^{}\[\],?]+\}|@\d+;|^qo(?=[a-z])|c[kptf]h|ch|sh|[a-z]',word)
            assert ''.join(special)==word
            stress+=special
    assert seen==ids
    return dict(basic=base,shape=shape,extended=extended,stress=stress),dict(sites=hc(repr(ids).encode()),pages=sorted(set(k[0]for k in ids)),rows=len(ids),wordslots=sum(len(l.words)for l in strict),usableBasic=len(words),extraWordsExcluded=lost)
def diploma(raw):
    # NFC, case and letter identities retained. This is a *code point* sensitivity only.
    return [c for c in U.normalize('NFC',raw)if U.category(c)[0]in 'LM' or c=='⁊']
def historical(n):
    seq=[];raw=[]
    if n in d.GER:
        doc=ET.parse(d.ck(d.E/(n+'.xml'),d.GER[n]))
        marks=d.pages(doc)
        for item in doc.iter('token'):
            a,b=marks[item.get('id')]
            if n=='F120' and {a[0],b[0]}&{'055','056'}:continue
            for tok in item.findall('tok_anno'):
                q=tok.get('utf')
                if n=='F120'and q.lower()in ('o','ć'):continue
                x=d.germ_word(tok)
                if x:
                    seq.extend(x[1]);raw+=diploma(q)
    elif n in d.UD:
        for line in d.ck(d.LAT/(n+'.txt'),d.UD[n]).read_text().splitlines():
            if not line.startswith('# text = '):continue
            for w in line[9:].split():
                if t:=d.norm(w):seq.extend(t);raw.extend(diploma(w))
    else:
        with d.zipfile.ZipFile(d.VIENNA) as z:
            assert z.comment.decode('ascii')==d.REV
            for k in sorted(f for f in z.namelist()if f'/{n}/final/'in f and f.endswith('.xml')):
                for m in ET.fromstring(z.read(k)).findall('.//{*}TextLine/{*}TextEquiv/{*}Unicode'):
                    for w in (m.text or '').split():
                        if t:=d.diplomatic(w):seq.extend(t);raw.extend(diploma(w))
    return {'normalized':seq,'literal':raw}
def scan(tag,text,vm=False):
    x=dict(n=len(text),inventory=sorted(set(text)),alphabet=len(set(text)),sha=hc(json.dumps(text,ensure_ascii=False,separators=(',',':')).encode()))
    for flag,(pa,pb)in masksets.items():
        x[flag]=measure(text,pa,pb,vm)
    print(tag,x['n'],x['alphabet'],[(k,x[k]['once']['longFirst']['maximum'],x[k]['once']['longFirst']['passes'],x[k]['once'].get('disjoint',{}).get('maximum'),x[k]['twice'].get('disjoint',{}).get('maximum')) for k in masksets],flush=True)
    return x
def main():
    out={'toy':toy(),'masked':[m1,m2],'vms':{},'controls':{},'verification':VERIFIED}
    for tag in SRC:
        for b in ('M','T'):
            words,p=check_vm(tag,b)
            k=tag+'_'+b;out['vms'][k]=dict(inputs=p)
            for mode,q in words.items():out['vms'][k][mode]=scan(k+'_'+mode,q,True)
    for n in [*d.GER,*d.UD,'ONB_4135','ONB_4680']:
        out['controls'][n]={mode:scan(n+'_'+mode,q)for mode,q in historical(n).items()}
    (D/'windows.json').write_text(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=1)+'\n')
if __name__=='__main__':main()

