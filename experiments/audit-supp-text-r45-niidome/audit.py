"""R45 independent supplemental counting and lexical checks; no source programs run."""
import argparse, hashlib, json, re, subprocess, unicodedata as Uc
from collections import Counter, defaultdict
from pathlib import Path
from xml.etree import ElementTree as E
from zipfile import ZipFile
BASE='07d789aec293a60351daf08747e163888bc6b56dd01bb5a7cbe6f1462d13ab51'
COMMIT='c11c64137ff319d4fe30ef69970e8ec616fcd2c4'
T='qokeey'; D='qokeedy'; X='qokee#152#y'; MARK='@152;'
def H(b):return hashlib.sha256(b).hexdigest()
def pin(p,m):
    if isinstance(m,str):m={'sha256':m}
    b=p.read_bytes();assert H(b)==m['sha256'] and (not m.get('bytes') or len(b)==m['bytes']),p
    return b
def norm(s):return ''.join(x for x in Uc.normalize('NFD',s.casefold())if Uc.category(x)!='Mn')
def read(raw):
    rows={}; sec=qu=page=None
    for line in raw.decode('utf8').splitlines():
        s=line.strip()
        if h:=re.match(r'^<(f[^.>]*?)>.*?\$I=(\w+)',s):
            page,sec=h.groups();qu=re.search(r'\$Q=(\w+)',s)[1];continue
        l,cut,t=s.partition('>')
        if not cut or not l.startswith('<f') or '.' not in l:continue
        q,_,k=l[1:].partition(',')
        p,_,j=q.partition('.')
        if not j.isdecimal():continue
        assert p==page and q not in rows,q
        rows[q]=(p,sec,qu,k,t.strip())
    return rows
def narrow(p):return bool(re.fullmatch('f[0-9]+[rv]?',p))
def toks(s,m,join=False,bar=False):
    if m in {'author','keep152','d152'}:
        if m!='author':s=s.replace(MARK,'#152#'if m=='keep152'else 'd')
        s=re.sub(r'@\d+;?','',s);s=re.sub(r'\{[^}]+\}','',s)
        seq=re.split('<->',s)if bar else [s.replace('<->','.')]
    else:
        seq=re.split(r'<[~-]>',s)if bar else [s.replace('<->','.')]
        seq=[re.sub(r'<[^>]+>','',a)for a in seq]
        if m=='keep_all':seq=[re.sub(r'@(\d+);',r'#\1#',a)for a in seq]
    out=[]
    for a in seq:
        if join:a=a.replace(',','')
        b=tuple(x for x in re.split('[., \t\r\n]+',a)if x)
        if b:out.append(b)
    return out
def flat(raw,m='notation',j=False):return tuple(x for a in toks(raw,m,j)for x in a)
def scores(rows,low,m,j=False,bar=False,p0=False):
    sec=defaultdict(Counter); q=defaultdict(Counter); c=Counter();pair=Counter()
    coords=[];faces=set();exp=Counter(); opp=Counter(); nrow=0
    for f,(p,i,g,role,s)in rows.items():
        if low and not narrow(p)or p0 and not role.endswith('P0'):continue
        nrow+=1
        for rec in (sec[i],q[g]):rec['rows']+=1
        for a in toks(s,m,j,bar):
            n=len(a);ct=Counter(a);c.update(ct)
            if ct[T]:faces.add(p)
            for rec in (sec[i],q[g]):
                rec['tokens']+=n;rec.update({w:ct[w]for w in (T,D,X)})
            for f0,k in [(T,ct[T]),(D,ct[D]),('either',ct[T]+ct[D])]:
                exp[f0]+=k*(k-1)/n
                opp[f0]+=k-int(a[-1]==f0 or f0=='either'and a[-1]in(T,D))
            for h,(u,v)in enumerate(zip(a,a[1:]),1):
                if u in (T,D,X) and v in (T,D,X):pair[u,v]+=1
                if u==v==T:
                    coords.append((f,h))
                    for rec in (sec[i],q[g]):rec['pairs']+=1
    g=Counter();r=Counter()
    for k,v in sec.items():
        (g if k in {'B','P'}else r).update(v)
    return dict(rows=nrow,tokens=c.total(),E=c[T],D=c[D],X=c[X],faces=len(faces),
        EE=pair[T,T],DD=pair[D,D],XX=pair[X,X],
        between_E_D=sum(pair[a,b]for a in (T,D)for b in (T,D)),between_E_D_X=pair.total(),
        expected={k:round(v,6)for k,v in exp.items()},opportunities=dict(opp),
        br=(g[T]/g['tokens'])/(r[T]/r['tokens']), sections=sec, quires=q, coords=coords)
def parallel(e,er,zone):
    a={l:flat(r[-1])for l,r in e.items()}; b={l:flat(r[-1])for l,r in er.items()}
    assert a.keys()==b.keys()
    yes=[]
    for l,s in a.items():
        for j,v in enumerate(s):
            if v!='qokee@152;y':continue
            assert len(s)==len(b[l]) and b[l][j]==D
            yes.append((l,j+1))
    print('RF-e literal qokee@152;y → RF-er qokeedy',len(yes),len({l for l,j in yes}),
      'narrow count',sum(narrow(l.split('.')[0])for l,j in yes))
    diff=[]
    for l,j in zone:
        x=a[l][j-1:j+1];y=b[l][j-1:j+1]
        assert tuple(v.replace(MARK,'d')for v in x)==y
        n=sum(MARK in t for t in x)
        if n:diff.append((l,j,n))
    print('original same-form pairs with at least one encoded member',diff,'count',len(diff))
    k=[(l,len(flat(r[-1],'keep152'))-len(flat(r[-1],'author')))for l,r in e.items()if narrow(r[0])]
    print('separately reintroduced positions',[(l,n)for l,n in k if n],sum(n for l,n in k))
    print('literal qokeedy while erasing, lost when retaining @152;',
      [(l,flat(v[-1],'author').count(D)-flat(v[-1],'keep152').count(D))
       for l,v in e.items()if narrow(v[0]) and flat(v[-1],'author').count(D)!=flat(v[-1],'keep152').count(D)])
    assert len(yes)==72 and len(diff)==6
def archive_data(p,d):
    with ZipFile(p) as z:
        pr='voynich-manuscript-analysis-'+COMMIT+'/'
        for n,w in json.loads((d/'claims.json').read_text()).items():
            assert H(z.read(pr+n))==w['sha256']
        f=z.read(pr+'DEFINITIVE_DICTIONARY_AND_TRANSLATION.md').decode()
        x=re.search(r'\*\*EVA text \(20 lines\):\*\*\s+\x60{3}\s+(.*?)\s+\x60{3}',f,re.S)[1]
        xx=[tuple(a.split('.'))for a in x.splitlines()]
        assert len(xx)==20
        row=z.read(pr+'analysis/validation/cross_validation_translation.md').decode().splitlines()[709]
        assert row.startswith('**Line 8**: ')
        return xx,tuple(row.split(': ',1)[1].split('.')),z.read(pr+'archive/data/RF1b-e.txt')
def greek(raw):
    def content(n):
        tag=n.tag.rsplit('}',1)[-1]
        if tag in ('note','lb','pb','milestone'):return ''
        return (n.text or '')+''.join(content(x)+(x.tail or '')for x in n)
    def search(q):
        return [x for x in re.findall(r'[^\W\d_]+',q,re.UNICODE)if re.search(r'δρα[χγ]μ',norm(x))]
    book=next(x for x in E.fromstring(raw).iter()if x.get('subtype')=='book'and x.get('n')=='3')
    chapters={int(c.get('n')):c for c in book if c.get('subtype')=='chapter'and c.get('n','').isdecimal()}
    hits={}
    for n,x in chapters.items():
        txt=[content(v)for v in x.iter()if v.tag.endswith('}p')];note=[''.join(v.itertext())for v in x.iter()if v.tag.endswith('}note')]
        label=re.findall(r'[^\W\d_]+',txt[0],re.UNICODE)[0]
        hits[n]=(label,search(' '.join(txt)),search(' '.join(note)))
    for n in (136,140,143,147,150):print('Wellmann Greek Book III',n,*hits[n])
    pos=[j for j,o in hits.items()if o[1]]
    print('Wellmann recorded chapter count/bounds/III.160?',len(chapters),min(chapters),max(chapters),160 in chapters,
        'nearest literal positives surrounding III.143',max(n for n in pos if n<143),min(n for n in pos if n>143))
def english(path):
    raw=subprocess.check_output(['pdftotext','-layout','-f','547','-l','571',str(path),'-']).decode()
    h=list(re.finditer(r'(?m)^[ \t]*3-([0-9]{3})\.',raw)); c={}
    for m,n in zip(h,h[1:]+[None]):
        i=int(m[1]);s=raw[m.end():n.start()if n else len(raw)]
        s=re.sub(r'-[ \t]*\n[ \t]*','',s)
        a=re.findall(r'\b(?:drachm|dracm|dram)[a-z]*\b',s,re.I)
        b=re.findall(r'\bteaspoon(?:ful)?s?\b',s,re.I)
        c[i]=(s.split()[0],a,b)
    assert 139 in c and 171 in c and all(j in c for j in range(140,171))
    print('English III.140–170 with any literal stem',[i for i in range(140,171)if c[i][1]])
    for i in (143,147,153,157,160,167):print('English III',i,*c[i])
def main():
    p=argparse.ArgumentParser()
    for a in ('original','workspace','src','image'):p.add_argument(a,type=Path)
    a=p.parse_args();o=a.original;w=a.workspace
    L=pin(o/'SHA256SUMS',BASE).decode().splitlines()
    for h,n in (l.split(maxsplit=1)for l in L):pin(o/n,h)
    m=json.loads((o/'SOURCES.json').read_text())
    translate={'D':w/'voy_marginal','C':a.src,'R':w/'voynich-decipherment','A':a.image,'O':w/'voy-cipher-facs'}
    paths={k:translate[k[0]]/k[2:]for k in m}
    for k,f in paths.items():pin(f,m[k])
    txt18,sec,ar=archive_data(paths['D:m19Nii.zip'],o)
    assert ar==paths['R:calendar/RF1b-e.txt'].read_bytes()
    print('verified input inventory',len(L),len(m),len(json.loads((o/'claims.json').read_text())))
    w=subprocess.check_output(['pdftotext','-f','20','-l','20',str(paths['C:45ivt.pdf']),'-']).decode()
    assert 'Astronomical (excluding zodiac)'in w and 'Marginal stars only'in w
    docs={k:read(paths['R:'+f].read_bytes())for k,f in [('RF-e','calendar/RF1b-e.txt'),('RF-er','calendar/RF1b-er.txt'),('ZL','ZL3b-n.txt'),('IT','calendar/IT2a-n.txt')]}
    rf=docs['RF-e']; orig=json.loads((o/'counters.json').read_text())
    for name,z,y,bar,p0 in [('author-narrow',True,'author',False,False),
      ('author-panels',False,'author',False,False),
      ('keep152-narrow',True,'keep152',False,False),('d152-narrow',True,'d152',False,False),
      ('all-signs-barring-image-narrow',True,'keep_all',True,False),
      ('all-signs-barring-image-panels',False,'keep_all',True,False),
      ('all-signs-barring-image-panels-P0',False,'keep_all',True,True)]:
        v=scores(rf,z,y,False,bar,p0)
        k=('rows','tokens','E','D','X','faces','EE','DD','XX','between_E_D','between_E_D_X','expected','opportunities')
        print(name,{x:v[x]for x in k},'B+P/rest',round(v['br'],6))
        print('sections',{k:(q['rows'],q['tokens'],q[T],q['pairs'])for k,q in sorted(v['sections'].items())})
        print('quire T',dict(v['quires']['T']))
        if y=='author':
            q=orig['RF-restricted'if z else 'RF-panels']['all']
            assert (v['rows'],v['tokens'],v['E'],v['EE'])==(q['lines'],q['tokens'],q['hits'],q['pairs'])
            if z:zone=v['coords']
    for k,t in docs.items():
        for j in (False,True):
            a=scores(t,False,'notation',j)
            b=sum(v==flat(t[f'f3r.{n}'][-1],'notation',j)for n,v in enumerate(txt18,1))
            cl=[l for l,r in t.items()if l.startswith('f90r1.')and r[3].endswith('P0')]
            assert cl[7]=='f90r1.8'
            print(k,'join'if j else 'split','pairs E/D',(a['EE'],a['DD']),'f3r identical',b,
                  'f90r1.8 identical',flat(t['f90r1.8'][-1],'notation',j)==sec,'B+P/rest',round(a['br'],5))
    print('local token positions:', {l:{k:[[j+1 for j,x in enumerate(flat(b[l][-1],'notation',c))if x==T]
           for c in (False,True)]for k,b in docs.items()}for l in ('f3r.13','f3r.14','f90r1.8')})
    parallel(rf,docs['RF-er'],zone)
    a=json.loads((o/'audit.json').read_text())['plate']
    for k,v in a['anonymousAI'].items():
        r=v['details']
        print('earlier image votes, no new votes:',k,r['control']['match'],r['control']['n'],r['target']['match'],r['target']['n'])
    greek(paths['C:45Dio.xml'].read_bytes())
    english(paths['C:45English.pdf'])
if __name__=='__main__':main()
