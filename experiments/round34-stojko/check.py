"""Test the three pre-registered projections without importing any author's program."""
import math,os,collections,sys,re,hashlib,json,html,random,itertools
from pathlib import Path
import lxml.html
from PIL import Image,ImageChops
R=Path(os.environ.get("VM_ROOT",".."));DATA=Path(os.environ.get("VM_STOJ","../lstrong"))
sources=['ZL3b-n.txt','structure/IT2a-n.txt','calendar/RF1b-er.txt']
CYR={'В':'o','Л':'l','К':'d','Х':'d'}
names=['f5v','f18r','f19r']
def cy(s):return ''.join(CYR.get(c,'')for c in s.upper())
def dark(s):return ''.join(c for c in s.upper() if c in 'БВГҐДЖЗЙКЛМНПРСТФХЦЧШЩ')
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def texts():
    for l in Path('LOCK').read_text().splitlines():
        h,f=l.split()
        path=DATA/Path(f).name if f.startswith('../')else R/f if f in sources else Path(f)
        assert sha(path)==h, f
    imgs=[Image.open(DATA/(s+'.gif')).convert('RGB')for s in ['ABC1','ABC2']]
    assert ImageChops.difference(*imgs).getbbox()==None
    raw=(DATA/'att2.html').read_bytes().decode('cp1251')
    ol=re.findall(r'<ol\b[^>]*>(.*?)</ol>',raw,re.I|re.S)
    assert len(ol)==6
    I,II=[[' '.join(html.unescape(re.sub('<[^>]*>',' ',part)).split()) for part in re.split(r'<li\b[^>]*>',body,flags=re.I)[1:]] for body in ol[1:3]]
    assert len(I)==len(II)==6
    def wiki(file,old):
        d=lxml.html.fromstring((DATA/file).read_bytes()).xpath("//*[contains(@class,'mw-parser-output')][1]/*")
        txt=d[7].text_content() if old else '\n'.join(e.text_content() for e in d[1:15])
        vals=re.findall(r'(?:^|\n)\s*(\d+)\.\s*([^\n]+)',txt)
        assert [int(n)for n,s in vals]==list(range(1,15)),[n for n,s in vals]
        return [s for n,s in vals]
    W=wiki('wk04.html',True); W2=wiki('stojko.html',False)
    checks={'I_II':{'projection_per_line':[cy(a)==cy(b) for a,b in zip(I,II)],'consonants_per_line':[dark(a)==dark(b)for a,b in zip(I,II)],'I_II_total_consonants':[len(dark(''.join(x)))for x in [I,II]]},
            'wiki_04_current':{'projection_per_line':[cy(a)==cy(b)for a,b in zip(W,W2)],'consonants_per_line':[dark(a)==dark(b)for a,b in zip(W,W2)]}}
    return {k:[cy(s)for s in v] for k,v in [('f5v',I),('f18r',W)]},checks
def transcrit(source):
    by=collections.defaultdict(list); audit={}
    for line in (R/source).read_text(encoding='latin-1').splitlines():
        m=re.match(r'^<(f[0-9]+[rv][0-9]*)\.([^>,]+),.P0>\s*(.*)',line)
        if not m:continue
        page,idx,t=m.groups()
        z=re.sub(r'<[^>]*>','',t)
        z=re.sub(r'@[\d]+;','?',z)
        z=re.sub(r'[{}]','',z)
        sign=lambda s:''.join(e for e in s if e in 'old')
        main=sign(re.sub(r'\[([^:\]]*):[^\]]*\]',r'\1',z))
        if page in names:
            candidates={''}
            for chunk in re.split(r'(\[[^\]]*\])',z):
                options=[sign(x)for x in chunk.strip('[]').split(':')]
                candidates={a+b for a in candidates for b in options}
            assert main in candidates
            audit[(page,idx)]={'markers':re.findall(r'[*!?]|@[0-9]+;|\[[^]]*\]|\{[^}]*\}',t),'projections':sorted(candidates)}
        by[page].append((idx,main))
    return dict(by),audit
def metric(pat):
    if not pat:return len
    # Myers bit-vector global Levenshtein on a single Python arbitrary-width integer
    m=len(pat);b=1<<(m-1)
    masks=collections.defaultdict(int)
    for i,c in enumerate(pat):masks[c]|=1<<i
    def d(s):
        plus,minus,score=-1,0,m
        for c in s:
            x=masks[c]|minus
            z=(((x&plus)+plus)^plus)|x
            hp=minus|~(z|plus);hm=plus&z
            if hp&b:score+=1
            elif hm&b:score-=1
            hp=hp<<1|1
            minus=hp&z; plus=hm<<1|~(z|hp)
        return score
    return d
def ref(a,b):
    v=list(range(len(b)+1))
    for i,c in enumerate(a,1):
        w=[i]
        for j,h in enumerate(b,1):
            w.append(min(w[-1]+1,v[j]+1,v[j-1]+(c!=h)))
        v=w
    return v[-1]
def selftest():
    tiny=[''.join(v)for n in range(6)for v in itertools.product('od',repeat=n)]
    for a in tiny:
        d=metric(a)
        for b in tiny:assert d(b)==ref(a,b)
def score(rows,info,selected):
    out={}
    source={n:''.join(t for _,t in rr)for n,rr in rows.items()}
    counts=collections.Counter(source.values())
    # Simple mechanically planted positive on the real order, preserving the projected lengths
    back={'o':'В','d':'К','l':'Л'}
    assert all(cy(''.join(back[c] for c in s))==s for s in source.values())
    out['plant']={'panels':len(rows),'long30':sum(len(s)>=30 for s in source.values()),'unique_long30':sum(len(s)>=30 and counts[s]==1 for s in source.values())}
    for f,labels in [('f5v',['f5v']),('f18r',['f18r','f19r'])]:
        wanted=selected[f]; path=''.join(wanted);d=metric(path)
        dist=sorted((d(s),key)for key,s in source.items())
        assert len(source)>100
        rec=out[f]={'input_length':len(path),'best':dist[:5],'ties_at_best':[n for v,n in dist if v==dist[0][0]]}
        for g in labels:
            ids=[x for x,v in rows[g]];units=[v for x,v in rows[g]]
            assert d(source[g])==ref(path,source[g])
            aligned=[]

            for i in range(max(len(units),len(wanted))):
                entry=rows[g][i] if i<len(units)else ('',None)
                idx,ss=entry;st=wanted[i]if i<len(wanted)else None
                aligned.append({'line':idx,'iv':ss,'proposed':st,'distance':ref(ss or '',st or ''),'markers':info.get((g,idx),{}).get('markers',[])})
            alternatives=[info[(g,idx)]['projections']for idx in ids]
            assert math.prod(len(ls) for ls in alternatives)<100000
            vals=[d(''.join(v))for v in itertools.product(*alternatives)]
            rec[g]={'length':len(source[g]),'distance':d(source[g]),'rank':1+sum(v<d(source[g])for v,n in dist),'ties':sum(v==d(source[g])for v,n in dist),
                    'per_line_equal':sum(x['iv']==x['proposed']for x in aligned),'line_sum':sum(x['distance']for x in aligned),'alternative_min':min(vals),'alternative_max':max(vals),'rows':aligned}
    return out
if __name__=='__main__':
    selftest()
    data,checks=texts()
    details={f:score(*transcrit(f),data)for f in sources}
    print(json.dumps({'checks':checks,'score':details},ensure_ascii=False,indent=2))
