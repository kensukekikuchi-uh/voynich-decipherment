"""Ancillary controls, physical line edges and all comma choices.
Read local sources only. No imported author code is executed."""
from aggregate import *
from validate import grade,summary,groups
import ast,itertools
NAMES=['ZL3b-n.txt','calendar/IT2a-n.txt','calendar/RF1b-er.txt']
def istext(seg):return re.fullmatch('P[1-4]?|R',seg)!=None
def fair():
    pub,_=obtain()
    raw=source()
    main=merged(raw);pilot=learn(pub,main)
    ans={}
    for name,rows in [('paragraph_H',merged([v for v in raw if istext(v[2]) and v[4]=='H'])),
                      ('paragraph_all',merged([v for v in raw if istext(v[2])])),
                      ('all_H',merged([v for v in raw if v[4]=='H']))]:
        scores={k:grade(p,rows.get(k,[]),pilot) for k,p in pub.items()}
        ans[name]={}
        for g,ks in groups(pub).items():
            st=summary(scores[k] for k in ks)
            ans[name][g]={z:st[z] for z in ['rows','literal_ok','literal_ok_info','strong','predicted','len_eq']}
    # Any single complete witness, with or without '{label:}' insertion.
    one=defaultdict(list)
    for row in raw:
        i,f,seg,n,who,payload=row
        if (f,n) not in pub: continue
        for mode in ('index','no_embed'):
            tok=merged([row],mode).get((f,n),[])
            tested=grade(pub[f,n],tok,pilot)
            one[f,n].append((seg,who,mode,tested))
    for paragraph in (True,False):
        name='any_one_paragraph' if paragraph else 'any_one'
        ans[name]={}
        for g,ks in groups(pub).items():
            matches=[]
            for k in ks:
                if any(d['lit_ok'] for seg,who,mode,d in one[k] if not paragraph or istext(seg)):
                    matches.append(k)
            ans[name][g]={'rows':len(ks),'literal_ok':len(matches),'matches':matches}
    return ans
def published_statistic():
    html=json.loads(blob('42japi.json'))['article']['body_html']
    code=lxml.html.fromstring(html).xpath('//pre/code')[0].text_content()
    # Inspect syntax and read string literals. Do not import or execute.
    t=ast.parse(code)
    fn=[n for n in t.body if isinstance(n,ast.FunctionDef)]
    assert [n.name for n in fn]==['analyze_topology']
    calls=Counter(ast.unparse(x.func) for x in ast.walk(fn[0]) if isinstance(x,ast.Call))
    vars={n.targets[0].id:n.value for n in ast.walk(fn[0]) if isinstance(n,ast.Assign) and isinstance(n.targets[0],ast.Name)}
    vals=[e.value for e in vars['fluid_prefixes'].elts]
    assert vals==['qo','ch','sh','ok']
    assert 'w.startswith' in calls and not any(n.endswith('endswith') for n in calls)
    assert 'line[0]' in code and 'line[-1]' in code
    assert not any(isinstance(x,ast.Return) for x in ast.walk(fn[0]))
    return dict(code_sha256=digest(code),functions=[n.name for n in fn],calls=calls,prefixes=vals)
PFX=('qo','ch','sh','ok')
def good(w):return bool(re.fullmatch('[a-z]+',w))
def yes(w):return w.startswith(PFX)
def favorable(w):return (10 if yes(w) or not good(w) else 0)-7
def best(piece):
    a=piece.split(',')
    dp=[0]
    for j in range(1,len(a)+1):
        dp.append(max(dp[i]+favorable(''.join(a[i:j])) for i in range(j)))
    return dp[-1]
def mechanical(rows):
    # Equivalent of the displayed four-prefix computation and two counters.
    assert all(rows)
    tokens=[w for words in rows for w in words]
    n=sum(yes(w) for w in tokens)
    return n,len(tokens),Counter(w[0] for w in rows),Counter(w[-1] for w in rows)
def tests():
    test=['ody qokar chey shol okdy'.split(),'ody qokar chey shol okdy'.split()]
    assert mechanical(test)[:2]==(8,10)
    assert all(w[-1].endswith('dy') for w in test)
    test[-1][-1]='oky'
    assert mechanical(test)[:2]==(8,10)
    assert not all(w[-1].endswith('dy') for w in test)
    n=0
    for k in range(1,6):
        for a in itertools.product(['q','o','ch','ok','?'],repeat=k):
            b=-1000
            for edges in itertools.product(['','.'],repeat=k-1):
                s=a[0]+''.join(d+w for d,w in zip(edges,a[1:]))
                b=max(b,sum(map(favorable,s.split('.'))))
            assert best(','.join(a))==b
            n+=1
    return {'unchanged_prefix_num_total':[8,10],'dy_endings_before_after':[2,1],'comma_cases':n}
def physical(name,more=False):
    loc={};bio=[]
    for line in blob(name).decode('latin1').splitlines():
        hdr=re.match(r'^<(f\d+[rv])>\s*<!',line)
        if hdr and hdr[1] in FACES and '$I=B' in line:bio.append(hdr[1])
        m=re.match(r'^<(f\d+[rv])\.(\d+),.(P[01])>\s*(.*)',line)
        if not m or m[1] not in FACES or (m[3]!='P0' and not more):continue
        f,n,g,b=m.groups()
        b=re.sub(r'<![^>]*>|<[%$]>','',b).replace('<->','.')
        assert not re.search(r'\s',b)
        assert not re.search(r'\[[^]]*[,.]',b)
        runs=[s for s in b.split('.') if s]
        assert runs and all(not r.startswith(',') and not r.endswith(',') and ',,' not in r for r in runs)
        assert (f,int(n)) not in loc
        loc[f,int(n)]=runs
    assert sorted(bio)==sorted(set(FACES)-{'f76r'})
    return loc
def resolve(runs,split):
    return [w for r in runs for w in (r.split(',') if split else [r.replace(',','')])]
def report(rows):
    clean=[[w for w in row if good(w)] for row in rows]
    cnt=Counter(w for row in rows for w in row if good(w))
    first=Counter(row[0] for row in rows if good(row[0]))
    last=Counter(row[-1] for row in rows if good(row[-1]))
    exact=sum(cnt.values());n=sum(map(len,rows));unknown=n-exact
    hits=sum(cnt[w] for w in cnt if yes(w))
    def cond(test,c):
        return {'at_edge':sum(c[k] for k in c if test(k)),
                'in_corpus':sum(cnt[k] for k in cnt if test(k))}
    a=cond(lambda w:w.endswith('dy'),last)
    if not unknown:
        u,t,c1,c2=mechanical(rows)
        assert (u,t)==(hits,n) and c1==first and c2==last
    return dict(n_lines=len(rows),eligible_ending=last.total(),
       unk_ending=len(rows)-last.total(),known_nondy=last.total()-a['at_edge'],
       known=exact,total=n,unknown=unknown,prefix=hits,
       per_prefix={p:sum(cnt[w] for w in cnt if w.startswith(p)) for p in PFX},
       pct=round(100*hits/exact,4),max_pct=round(100*(hits+unknown)/n,4),end_dy=a,
       end_am=cond(lambda w:w.endswith('am'),last),am=cond(lambda w:w=='am',last),
       starts_o=cond(lambda w:w.startswith('o'),first),
       fachys=cond(lambda w:w=='fachys',first),
       most_common_head=first.most_common(3),most_common_tail=last.most_common(3))
def sets():
    return {'printed':SHOW,'printed_B':[f for f in SHOW if f!='f76r'],
      'B_rest':[f for f in FACES if f not in SHOW],
      'B_other_leaves':[f for f in FACES if f[:-1] not in {s[:-1] for s in SHOW}],
      'all_B':[f for f in FACES if f!='f76r'],'Q13':FACES,**{f:[f] for f in FACES}}
def terminal(physical_all):
    keys=sorted(k for k in set.intersection(*(set(x) for x in physical_all)) if k[0]=='f77r')
    for k in keys:
        v={resolve(r[k],split)[-1] for r in physical_all for split in (True,False)}
        if len(v)==1 and good(next(iter(v))) and not next(iter(v)).endswith('dy'):
            return [k,next(iter(v))]
    raise ValueError('no eligible case')
def main():
    out={'fair':fair(),'code':published_statistic(),'diagnostics':tests(),'counts':{}}
    vals=out['counts']
    for more in (False,True):
        allp=[]
        for name in NAMES:
            loc=physical(name,more);allp.append(loc)
            t=name.split('/')[-1].split('-')[0]+('_P0P1' if more else '_P0')
            vals[t]={}
            for g,fs in sets().items():
                runs=[v for k,v in loc.items() if k[0] in fs]
                vals[t][g]={k:report([resolve(x,b) for x in runs]) for k,b in [('split',True),('joined',False)]}
                vals[t][g]['threshold_max']=sum(best(z) for v in runs for z in v)
                assert vals[t][g]['threshold_max']>=max(10*(p['prefix']+p['unknown'])-7*p['total'] for k,p in vals[t][g].items() if k!='threshold_max')
        if not more:out['nondy_control']=terminal(allp)
    rows=merged(source());ref=obtain()[0]
    vals['reconstructed']={g:report([[v[0] for v in rows[k]] for k in rows if k[0] in fs]) for g,fs in sets().items()}
    vals['matching_printed']=report([[v[0] for v in rows[k]] for k in ref if grade(ref[k],rows.get(k,[]),{})['lit_ok']])
    print(json.dumps(out,indent=1,ensure_ascii=False))
if __name__=='__main__':main()
