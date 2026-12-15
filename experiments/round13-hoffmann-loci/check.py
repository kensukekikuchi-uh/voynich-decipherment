"""Same-edition test at pre-specified words. See PLAN, SCOPE, PARAGRAPHS, README.
  python3 -B check.py article.html folder_with_3_IVTFFs
"""
from extract import *
M=Path(__file__).resolve().parent
def clean(s):
    s=re.sub(r'(?<=[a-z])<![^>]*>(?=[a-z])','~',s)
    s=re.sub(r'<[%$]>|<![^>]*>','',s)
    # brackets, braces and supplied material may contain doubtful dots, etc.
    s=re.sub(r'\[[^\]]*\]|\{[^}]*\}', '?',s)
    return s.replace('<->','|').replace('<~>','|')
def lines(path):
    assert hashlib.sha256(path.read_bytes()).hexdigest()==FILES[path.name]
    r=collections.defaultdict(list)
    for l in path.read_text(encoding='utf-8-sig').splitlines():
        a=re.fullmatch(r'<(\w+\.\w+),([^>]+)>\s*(.*)',l)
        if not a: continue
        loc,role,s=a.groups()
        if len(role)!=3: continue
        r[loc.split('.')[0]].append((loc,role,s))
    return r
def group(p,scheme='explicit'):
    current=None;out=[]
    for loc,role,s in p:
        if role[1:]!='P0':continue
        if (scheme=='erratum_off' and role[0]=='@') or (scheme=='explicit' and '<%>' in s):
            current=[]
            out.append(current)
        if current is not None:current.append((loc,role,s))
        if scheme=='explicit' and '<$>' in s: current=None
    return out
def select(p,r,scheme='explicit'):
    if r['paragraph'] is None: q=[v for v in p if v[1][1:]=='P0']
    else:
        paras=group(p,scheme)
        if len(paras)<r['paragraph']:return None,'paragraph absent'
        q=paras[r['paragraph']-1]
    if not q or r['line']>len(q):return None,'line absent'
    return q[max(-1,r['line']-1)],None
def words(s,mode='strict'):
    z=clean(s)
    if mode=='small':z=z.replace(',','')
    if mode=='large':z=z.replace(',','.')
    return [t for t in re.split(r'[.|\s]+',z)if t]
def read(z,j,mode='strict'):
    if not 1<=j<=len(z):return None,'rank absent'
    if not re.fullmatch('[a-z]+',z[j-1]):return None,'uncertain'
    if mode=='strict' and any(not re.fullmatch('[a-z]+',x) for x in z[:j-1]):
        return None,'prior uncertainty'
    return z[j-1],None
def detail(w,c,g,b,lookup):
    ps=g.parses(w); best=g.best(ps)
    extra=b.parses(w); other=b.best(extra)
    return dict(word=w, target=c,declared=c in [eva(x) for x in g.I],in_ch3=w in EXCEPTIONS,
        appendix=lookup.get(w,[]),word_exact=w==c,prefix=w.startswith(c),
        any_parse=bool(ps),many_I=len({x[0]for x in ps})>1,legal=any(eva(x[0])==c for x in ps),
        preferred=len(best)==1 and eva(best[0][0])==c,top=[eva(x[0]) for x in best],
        grant_legal=any(eva(x[0])==c for x in extra),
        grant_preferred=len(other)==1 and eva(other[0][0])==c)
def endpoint(q,r,g,b,lookup,mode='strict',err=None,joint=False):
    if q is None:return {'reason':err}
    loc,role,s=q;z=words(s,mode);k=r['word'] if r['word']>0 else len(z)
    d={'locus':loc,'rank':k,'context':z,'EVA':r['EVA']}
    for delta,tag in enumerate(['left','center','right'],-1):
        w,why=read(z,k+delta,mode)
        if not delta and w and joint:
            u,why=read(z,k+1,mode);w=w+u if u else None
        if not w:d[tag]={'reason':why}
        else:d[tag]=detail(w,r['EVA'],g,b,lookup)
    return d
def tally(d,field='center'):
    items=[v[field] for v in d if 'word'in v.get(field,{})]
    reasons=collections.Counter(v.get('reason',v.get(field,{}).get('reason')) for v in d if 'word'not in v.get(field,{}))
    return {'all':len(d),'eligible':len(items),
        **{k:sum(int(x[k]) for x in items) for k in ['declared','word_exact','prefix','any_parse','many_I','legal','preferred','grant_legal','grant_preferred','in_ch3']},
        'in_appendix':sum(bool(x['appendix'])for x in items),'unscored':dict(reasons)}
def score(rows,p,g,b,lookup,mode='strict',scheme='explicit',zl=None):
    items=[]
    for i,r in enumerate(rows):
        if r['category']!='main':continue
        t=p[r['face'].split('-')[0]]
        if zl is None:q,e=select(t,r,scheme)
        else:
            src,_=select(zl[r['face'].split('-')[0]],r,'explicit')
            q=next((x for x in t if src and x[0]==src[0] and x[1][1:]=='P0'),None)
            e='missing locus'if q is None else None
        d=endpoint(q,r,g,b,lookup,mode,e)
        d.update(id=i+1,star=r['star'],panel='-' in r['face'],exposed=r['face'] in ['f34v','f37v'])
        items.append(d)
    stats={}
    for k in ('left','center','right'):
        stats[k]=tally(items,k)
        if k=='center':continue
        ok=[x for x in items if 'word'in x.get(k,{}) and 'word'in x.get('center',{})]
        stats['matched_'+k]={'center':tally(ok),k:tally(ok,k)}
    for key in ('panel','star','exposed'):
        for flag in (False,True):
            stats[key+'_'+str(flag)]=tally([x for x in items if x[key]==flag])
    stats['no_already_named']=tally([x for x in items if not x.get('center',{}).get('appendix') and not x.get('center',{}).get('in_ch3') and not x['exposed']])
    return {'stats':stats,'rows':items}
def specials(rows,p,g,b,lookup):
    out=[]
    for r in rows:
        if r['category'] not in ('PUA apostrophe separated from code','two possible lines','explicit two words','last word'):continue
        t=p[r['face']]
        for n in ([6,7] if r['line'] is None else [r['line']]):
            a=r|{'line':n}
            q,e=select(t,a)
            if n==-1 and q and q!=t[-1]:q,e=None,'last locus not P0'
            out.append([r['category'],r['face'],n,endpoint(q,a,g,b,lookup,'strict',e,r['category']=='explicit two words')])
    return out
def sequence(p,g):
    y=eva('919h19');assert y=='ychykchy'
    t=eva('9h1o1');assert t=='ykchoch'
    traces={q:[] for q in ('whole','fixed_dots','dots_and_comma')}
    similar=[]
    for face,ls in p.items():
        for loc,role,s in ls:
            if role[1:]!='P0':continue
            z=clean(s)
            for j,w in enumerate(words(s),1):
                if w==y:traces['whole'].append([loc,j,w])
            for tag,q in [('fixed_dots',re.sub(r'[.\s]','',z)),('dots_and_comma',re.sub(r'[.,\s]','',z))]:
                hits=[m.start() for m in re.finditer('(?='+y+')',q)]
                for j in hits:
                    traces[tag].append([loc,j,z])
                if face=='f16r' and not hits:
                    # approximate neighbors for the third claim, diagnostic only.
                    for j in range(len(q)-len(y)+2):
                        falls=[]
                        for k in [len(y),len(y)-1,len(y)+1]:
                            v=q[j:j+k]
                            if len(v)!=k or not re.fullmatch('[a-z]+',v):continue
                            if k==len(y):hit=sum(m!=n for m,n in zip(v,y))==1
                            else:
                                s1,s2=sorted([v,y],key=len)
                                hit=any(s2[:a]+s2[a+1:]==s1 for a in range(len(s2)))
                            if hit:falls.append(v)
                        if falls:similar.append([tag,loc,j,falls,z])
    labels=[x for x in p['f100v'] if x[1][1:]=='Lf']
    target=labels[5]
    u=words(target[2]);assert len(u)==1
    return {'target':y,'hits':traces,'similar_f16r':similar,'parse':g.summary(y),
      'f100vLf':{'locus':target[0],'label':u[0],'prefix':u[0].startswith(t),'entire':u[0]==t,'target':t,'parse':g.summary(u[0])}}
def main():
    h=doc(sys.argv[1]);g=Grammar(h);r=claims(h)
    assert r==json.loads((M/'claims.json').read_text())
    b=Grammar(h);b.I=b.I.union(x['font']for x in r if x['category']=='main')
    lookup=collections.defaultdict(list)
    for i in 'AB':
        for w,s,cla,num in appendices(h,i):
            lookup[w].append([i,num])
    raw={k[:2]:lines(Path(sys.argv[2])/k)for k in FILES}
    out={'n_primary_I':len(g.I),'n_granted':len(b.I)}
    for k,p in raw.items():
        v={'literal':sequence(p,g),'special_diagnostics':specials(r,p,g,b,lookup)}
        v['explicit']=score(r,p,g,b,lookup)
        for mode in ('small','large'):
            v[mode]=score(r,p,g,b,lookup,mode=mode)
        v['erratum_off']=score(r,p,g,b,lookup,scheme='erratum_off')
        if k=='RF':v['ZL_locus_only']=score(r,p,g,b,lookup,zl=raw['ZL'])
        out[k]=v
    print(json.dumps(out,indent=1,ensure_ascii=False))
if __name__=='__main__':main()

