"""R26: check stated and comparison correspondences, without redistributing source text."""
from pathlib import Path
import zipfile, xml.etree.ElementTree as ET, collections as C, re, hashlib, unicodedata as U, json, os, csv
import numpy as np
from itertools import groupby
D=Path(os.environ.get("VOY_MARG_DATA","inputs"))
H=Path(__file__).resolve().parent
M="6600b39f7264ed136659e36bccef6ffa88faef49177baaa02a17f5bf74df70f1"
def src(lang):
    pkg=D/'m26alc.zip'
    assert hashlib.sha256(pkg.read_bytes()).hexdigest()==M
    with zipfile.ZipFile(pkg) as z:
        a=ET.fromstring(z.read('alcorpus_0.4.0/Avic_Canon_'+lang+'.xml'))
    for e in a.iter():e.tag=e.tag.split('}')[-1]
    return a.findall('.//body/div/div[@type="liber"]') if lang=='la' else a.findall('.//body/div[@type="book"]')
def events(e):
    if e.tag in ('note','sic'): return
    if e.tag=='choice':
        use=e.find('corr')
        if use is None: use=e[-1]
        assert use.tag=='corr'
        yield from events(use);return
    if e.tag in ('pb','lb','milestone'):yield e.tag,e.attrib
    if e.tag in ('head','p'): yield e.tag,''
    if e.text: yield 't',e.text
    for el in e:
        yield from events(el)
        if el.tail:yield 't',el.tail
    if e.tag in ('head','p'): yield 'stop',''
def lines(book,la):
    # strings kept in memory for local diagnostic inspection only
    pg='';aid='';pid=None;marks=[];tokens=[];heads=[];pages=[]
    for tag,v in events(book):
        if tag=='pb':pg=v['n']
        if la and tag=='lb':
            aid=pg+v['n'];marks.append(aid);tokens.append([]);heads.append(False);pages.append(pg)
        if not la and tag=='milestone' and v.get('type')=='koi' and v.get('unit')=='line':
            aid=v['n'];marks.append(aid);tokens.append([]);heads.append(True);pages.append(pg)
        if not tokens: continue
        if tag=='head' and not ''.join(tokens[-1]).strip(' \t\r\n¶▧'):heads[-1]=True
        if tag in ('head','p','stop'):tokens[-1].append(' ▧ ')
        if tag=='lb':tokens[-1].append('∆' if v.get('break')=='no' else ' ')
        if tag=='t':tokens[-1].append(v)
    out=[]
    for ts in tokens:
        t=U.normalize('NFKC',''.join(ts)).lower().replace('ـ','')
        t=''.join(c for c in t if not ('\u0600'<=c<='\u06ff' and U.category(c).startswith('M')))
        out.append(t)
    assert marks and len(marks)==len(tokens)
    return marks,out,heads,pages
def norm(forms):return re.sub(r'\s*∆\s*','', ''.join(forms))
def words(s):return re.findall('[^\\W\\d_]+|▧',s,flags=re.UNICODE)
def rows():
    return list(csv.DictReader((H/'lexicon.tsv').open(encoding='utf8'),delimiter='\t'))
def alignment():
    maps=[]; units=[]; whole=[]; langs=src('la'),src('ar')
    assert len(langs[0])==len(langs[1])==5
    for bi,(la,ar) in enumerate(zip(*langs),1):
        ln,lt,lh,lp=lines(la,True); an,at,ah,ap=lines(ar,False)
        assert len(ln)==len(lt)
        # text before first marker is retained for full-book counts (no dependence on alignment)
        def full(b):
            arr=[]
            for tag,v in events(b):
                if tag in ('head','p','stop'):arr.append(' ▧ ')
                if tag=='lb':arr.append('∆' if v.get('break')=='no' else ' ')
                if tag=='t':arr.append(v)
            s=U.normalize('NFKC',norm(arr)).lower().replace('ـ','')
            return ''.join(c for c in s if not ('\u0600'<=c<='\u06ff' and U.category(c).startswith('M')))
        whole.append((bi,words(full(la)),words(full(ar))))
        counts=C.Counter(ln);locus={key:i for i,key in enumerate(ln) if counts[key]==1}
        ma=[(k, next(g)[0]) for k,g in groupby(enumerate(an),lambda x:x[1])]
        ac=C.Counter(k for k,i in ma)
        numeric={n for n in an if n[:1].isdigit()}
        q=dict(book=bi,la_lines=len(ln),ar_markers=len(an),numeric_distinct=len(numeric),
               numeric_resolved=sum(n in locus for n in numeric),grouped=len(ma))
        a=[locus.get(k) if ac[k]==1 else None for k,ix in ma]
        def valid(j):
            key=ma[j][0];p=a[j]
            if p is None or not key[:1].isdigit():return False
            if j>0 and a[j-1] is not None and a[j-1]>=p:return False
            if j+1<len(ma) and a[j+1] is not None and p>=a[j+1]:return False
            return True
        dr=C.Counter()
        for j in range(len(ma)-1):
            if not(valid(j) and valid(j+1)):dr['addr']+=1;continue
            lo,hi=a[j:j+2];(f,x),(g,y)=ma[j:j+2]
            if not(lh[lo] and lh[hi]):dr['head']+=1;continue
            if not 1<=hi-lo<=200:dr['length']+=1;continue
            ls,ars=words(norm(lt[lo:hi])),words(norm(at[x:y]))
            if not(set(ls)-{'▧'} and set(ars)-{'▧'}):dr['empty']+=1;continue
            units.append(dict(b=bi,fr=f,to=g,arl=ap[x],arlast=ap[y-1],n=hi-lo,l=ls,a=ars))
            dr['kept']+=1
        assert sum(dr.values())==len(ma)-1
        q['spans']=dict(dr);maps.append(q)
    return maps,units,whole
def variants(form,ar,broad):
    def expanded(a):
        if not ar:return {a}
        return {pre+ad+a for pre in ('','و','ف') for ad in ('','ب','ك','ل','ال','بال','كال','لل')
                if not(a.startswith('ال') and ad.endswith('ل') and ad!='ل')}
    return [set.union(*(expanded(a) for a in f.split(','))) if broad else {f.split(',')[0]} for f in form.split()]
def tags(side,keys,broad):
    ans=C.defaultdict(set)
    for j,k in enumerate(keys):
        vs=variants(k[side],side=='arabic',broad)
        for word in vs[0]:ans[word].add((j,len(vs)==1,tuple(sorted(vs[1])) if len(vs)>1 else ()))
    return ans
def count(ls,la,idx,nk):
    out=[0]*nk
    if not la: aset=set(ls)
    for i,w in enumerate(ls):
        for j,one,others in idx.get(w,()):
            if one or (la and i+1<len(ls) and ls[i+1] in others) or (not la and any(q in aset for q in others)):out[j]+=1
    return out
def phi(x,y):
    if not (0<np.sum(x)<len(x) and 0<np.sum(y)<len(y)):return None
    return round(float(np.corrcoef(x,y)[0,1]),6)
def run():
    m,u,w=alignment();r=rows();K=len(r);n=len(u)
    out={'zip':M,'alignment':m,'kept':n,'cases':{},'nterms':{}}
    for broad in [False,True]:
        lat,ara=tags("latin",r,broad),tags('arabic',r,broad)
        L=np.array([count(e['l'],True,lat,K) for e in u],np.int64)>0
        A=np.array([count(e['a'],False,ara,K) for e in u],np.int64)>0
        wL=np.array([count(ls,True,lat,K) for bi,ls,ars in w])
        wA=np.array([count(ars,False,ara,K) for bi,ls,ars in w])
        hits=np.sum(L&A,axis=0)
        if broad:
            blocks=C.defaultdict(list)
            for i,e in enumerate(u):
                blocks[(e['b'],sum(e['n']>c for c in (15,40,80)))].append(i)
            ids=[np.array(v,np.int64) for v in blocks.values()]
            rng=np.random.default_rng(20261215); trials=np.empty((9999,K),int);order=np.arange(n)
            for it in range(len(trials)):
                for g in ids:order[g]=rng.permutation(g)
                trials[it]=np.sum(L&A[order],axis=0)
            ps=(1+(trials>=hits).sum(axis=0))/10000
            controls=[j for j,key in enumerate(r) if key['set']=='control']
            grid={r[j]['id']:{r[i]['id']:phi(L[:,j],A[:,i]) for i in controls}for j in controls}
            ncs=sum(bool(hits[j]>1 and ps[j]<=.01) for j in controls)
            addr=sum(e['numeric_resolved'] for e in m)/sum(e['numeric_distinct'] for e in m)
            out.update(phi_grid=grid,control_pass=ncs,numeric_resolved=round(addr,6),gate=bool(addr>=.90 and ncs>=4))
        mode='broad' if broad else 'strict'
        def single(j):
            h=np.flatnonzero(L[:,j]&A[:,j])
            d=dict(la_text=int(wL[:,j].sum()),ar_text=int(wA[:,j].sum()) if r[j]['set'] not in ['phrase'] and len(r[j]['arabic'].split())==1 else None,
                   la_spans=int(L[:,j].sum()),ar_spans=int(A[:,j].sum()),both=int(hits[j]),
                   examples=[{t:u[i][t] for t in ('b','fr','to','arl','n')}for i in h[:5]])
            if broad:d.update(mean=round(float(trials[:,j].mean()),3),p=float(ps[j]),phi=phi(L[:,j],A[:,j]))
            return d
        out['cases'][mode]={k['id']:single(j) for j,k in enumerate(r)}
        la_names=sorted({q for k in r for p in k['latin'].split() for q in p.split(',')})
        ar_names=sorted({q for k in r for p in k['arabic'].split() for q in p.split(',')})
        for nm,names,which in [('la',la_names,1),('ar',ar_names,2)]:
            cc=C.Counter(z for b in w for z in b[which])
            out['nterms'][nm]={q:int(sum(cc[i] for i in variants(q,nm=='ar',False)[0])) for q in names}
        out['books']=[dict(b=bi,lwords=len(ls)-ls.count('▧'),awords=len(ars)-ars.count('▧')) for bi,ls,ars in w]
    return out
if __name__=='__main__':
    print(json.dumps(run(),ensure_ascii=False,indent=2,sort_keys=True))

