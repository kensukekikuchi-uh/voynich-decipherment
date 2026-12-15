#!/usr/bin/env python3
"""Independent text/coordinate audit of R49: no research package code imports."""
import argparse, hashlib, json, re
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from itertools import combinations,product
from math import comb
from statistics import median
from lxml import html

MANIFEST='6d93d70249914929914d88aaefb44df300ff62b0fe0138175232627c82ac225b'
HTMLBODY='87a5f95555b3cc5f30025d396e00339119b07989fc5584ad44a7319a4305b978'
def hash_file(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def j(p):return json.loads(p.read_text())
def manifest(d,name):
    return {x.split(maxsplit=1)[1].strip():x.split(maxsplit=1)[0] for x in (d/name).read_text().splitlines()}
def tags(text):
    return re.sub(r'<[^>]*>','',text.replace('<->','.').replace('<~>','.')).strip()
def raw_rows(path):
    z=defaultdict(list)
    for s in path.read_text('latin-1').splitlines():
        match=re.match(r'^<(f\d+[rv])\.(\d+),([^,<> ]+)>\s*(.*)$',s)
        if not match:continue
        f,i,t,r=match.groups()
        if not t.endswith('P0') or t.startswith('!'):continue
        z[f].append((int(i),r.startswith('<%>') or '<%>' in r,tags(r)))
    return z
def paras(rows, borrow=None):
    if not rows or not (borrow or rows[0][1]):return None
    starts={a for a,pa,_ in rows if pa} if borrow is None else borrow
    out={}
    for i,_,s in rows:
        if i in starts:
            seq=out[i]=[]
        seq.append((i,s))
    return out
def groups(s,join=False):
    t=s.replace(',', '' if join else '.')
    return tuple(x for x in re.split(r'\s|\.',t) if x)
def good(w):return bool(re.fullmatch('[a-z]+',w))
def counts(w):
    c=Counter(g for g in w if good(g))
    return dict(n=sum(c.values()),missing=len(w)-sum(c.values()),
        A=sum(v for k,v in c.items() if k.endswith(('daiin','dain'))),
        A0=c['daiin']+c['dain'], A1=c['daiin'], B=sum(v for k,v in c.items() if k.startswith('qo')),
        B0=sum(v for k,v in c.items() if k.startswith('qo') and len(k)>2))
def words_para(p,join=False):return tuple(w for _,s in p for w in groups(s,join))
def input_case(path):
    ht=html.fromstring(path.read_text()).xpath('//div[@class="plain notranslate"]')[0].text_content()
    assert hashlib.sha256(ht.encode()).hexdigest()==HTMLBODY
    xs=['']+ht.splitlines()
    q=tuple((i,int(m[1])) for i,r in enumerate(xs) if i>5600 and (m:=re.match(r'Recipe No\. (\d+) ',r.strip())))
    assert [n for i,n in q]==list(range(1,15))
    pattern=''.join({'hollow':'H','solid':'S','special':'*'}[re.findall('[A-Za-z]+',xs[i+1])[0].lower()] for i,n in q)
    # Functional examples immediately after their explicitly typed folio anchors.
    raw_examples={'f103r':xs[3168].strip().split(),'f104v':xs[3177].split('Functional interpretation')[0].strip().split()}
    assert len(raw_examples['f103r'])==len(raw_examples['f104v'])==6
    return dict(n=len(xs)-1,model=pattern,annex_line_type=[[n,i+1,pattern[n-1]]for i,n in q],
                example_term_counts={k:len(x)for k,x in raw_examples.items()}),raw_examples
def votes(d):
    tile=j(d/'tiles.json'); raw=j(d/'readers.json')
    labels={k:re.sub(r'\s','',v if isinstance(v,str)else ''.join(v)) for k,v in raw.items()}
    assert {len(r)for r in labels.values()}=={200}
    values=defaultdict(lambda: defaultdict(list))
    for placement, loc in enumerate(tile['cases']):
        values[loc[0]][loc[1]].append(placement)
    unaries=Counter()
    bymode={}
    for method,reader in [('binary','SG'),('strict','SG'),('detail','SG'),('readerS','S'),('readerG','G')]:
        by={}
        for f,bucket in values.items():
            marks=[]
            for ix,ijs in sorted(bucket.items()):
                raw_l=[labels[r][i] for i in ijs for r in reader]
                trans=str.maketrans('DR','?S' if method=='strict'else 'SS')
                lab=set(raw_l if method=='detail'else [x.translate(trans)for x in raw_l])
                marks.append(next(iter(lab)) if len(lab)==1 else '?')
                if method=='binary':unaries[len(ijs)]+=1
            by[f]=''.join(marks)
        bymode[method]=by
    duplicated={k:sum(len({label[i]for i in xx})==1 for ss in values.values()for xx in ss.values()if len(xx)>1)
                for k,label in labels.items()}
    return bymode,dict(physical=sum(unaries.values()),tile_multiplicity=unaries,duplicate_consistent_by_reader=duplicated,
                       mode_counts={m:Counter(''.join(a.values()))for m,a in bymode.items()})
def patterns(target,observed):
    a={}
    for order,seq in [('forward',observed),('reverse',observed[::-1])]:
        hist=Counter(sum(p not in ('*',mark) for p,mark in zip(target,sub))
                          for sub in combinations(seq,len(target)))
        a[order]={'tested':sum(hist.values()),'minimum':min(hist),'at_minimum':hist[min(hist)],'histogram':hist}
    return a

def score(labels,pars,k):
    a,b=('H','S') if k[0]=='A'else ('S','H')
    pools={c:[F(p[k],p['n'])for t,p in zip(labels,pars)if t==c]for c in (a,b)}
    if not (pools[a] and pools[b]):return None
    return sum(pools[a])/len(pools[a])-sum(pools[b])/len(pools[b])
def shift(s,k):return s[k:]+s[:k]
def calc_phase(face_data,feature):
    cs=Counter({F(0):1});score0=F(0)
    numfaces=len(face_data)
    totals={'H':Counter(),'S':Counter(),'?':Counter()}
    per={}
    for face,s,pars in face_data:
        if not ('H' in s and 'S' in s):return None
        byphase=Counter(score(shift(s,i),pars,feature)for i in range(len(s)))
        now=score(s,pars,feature)
        per[face]=str(now)
        score0+=now
        xs=Counter()
        for va, n in cs.items():
            for vb,m in byphase.items():xs[va+vb]+=n*m
        cs=xs
        for label,p in zip(s,pars):
            totals[label].update({'paragraphs':1,'occurrences':p[feature],'readable':p['n'],
                                 'missing':p['missing'],'nonempty':int(p[feature]>0)})
    return dict(mean=str(score0/numfaces),percentage_points=float(score0/numfaces*100),
        examined=sum(cs.values()),tie=cs[score0],ge=sum(x for y,x in cs.items()if y>=score0),
        per_face=per,counts=totals)
def loc_heights(f,raw_h,starts):
    rows=raw_h[f];z={}
    for i,y,*_ in rows:
        z[i]=None if y is None else F(str(y))
    for i,y in list(z.items()):
        if y is None:z[i]=(z[i-1]+z[i+1])/2
    step=median(z[i]-z[i-1]for i in range(2,len(z)+1))
    return [z[a]for a in starts],step
def mark_grid(f,stars,pars,stars_y,txt_y):
    starts=list(pars)
    c=[counts(words_para(p))for p in pars.values()]
    y,step=loc_heights(f,txt_y,starts)
    samples=defaultdict(list);mindist=None
    for cases in combinations(range(len(stars)),len(starts)):
        ds=[abs(v-stars_y[i])for v,i in zip(y,cases)]
        s=''.join(stars[i]for i in cases)
        samples['all'].append(s)
        if max(ds) <= step*F(3,2):samples['near'].append(s)
        ssum=sum(ds)
        if mindist is None or ssum<mindist:
            mindist=ssum
            samples['nearest']=[(s,cases)]
        elif ssum==mindist:samples['nearest'].append((s,cases))
    o={}
    for label in ('all','near','nearest'):
        seen=[x[0]for x in samples[label]] if label=='nearest'else samples[label]
        line={'tested':len(seen)}
        for k in ['A','A0','B']:
            s=[x for a in seen if (x:=score(a,c,k))is not None]
            line[k]={'positive':sum(z>0 for z in s),'used':len(s),
                    'min':str(min(s))if s else None,'max':str(max(s))if s else None}
        o[label]=line
    o['nearest_unmapped']=[[i+1 for i in range(len(stars))if i not in use]for _,use in samples['nearest']]
    o['star_count']=len(stars)
    o['paragraph_count']=len(starts)
    o['starts']=starts
    return o
def possible_ava(ps,k):
    case=[]
    for p in ps:
        cuts=set()
        for _,s in p:
            for b in re.split(r'[.\s]+',s):
                chunks=[x for x in b.split(',') if x]
                cuts.update(''.join(chunks[i:j])for i in range(len(chunks))for j in range(i+1,len(chunks)+1))
        if k=='A0':
            h=any(x in ('daiin','dain')for x in cuts)
        else:
            h=any(good(x) and x.endswith(('daiin','dain'))for x in cuts)
        case.append(h or any(not good(x) for x in cuts))
    return case
def eligibility(para,kind,starstr):
    states=[possible_ava(ps.values(),kind) for ps in para]
    mask=[any(p) for p in zip(*states)]
    count=Counter()
    never=None
    for seq in combinations(range(len(starstr)),len(mask)):
        miss={i+1 for i,k in enumerate(seq) if starstr[k]=='H' and not mask[i]}
        count[len(miss)]+=1
        never=miss if never is None else never & miss
    return dict(possible=sum(mask),unordered_floor=max(len(mask)-starstr.count('S')-sum(mask),0),
                 order_best=min(count),counts=count,always_absent=sorted(never))
def manuscript_example(p,targets,j):
    ws=tuple(w for _,_,s in p for w in groups(s,j))
    seq=iter(targets); now=next(seq,None); prog=0
    for w in ws:
        if w==now:
            prog+=1; now=next(seq,None)
    return {'freestanding_first':ws.count(targets[0]),'freestanding_connector':ws.count(targets[3]),
            'ordered_matched_prefix_count':prog,
            'as_gapless_substring':''.join(targets) in ''.join(ws),
            'n_raw_groups':len(ws)}
def assess(orig,repo,asc,raw,glyphs):
    assert hash_file(orig/'SHA256SUMS')==MANIFEST
    for lock in ['SHA256SUMS','VISUAL-LOCK','LOCK','UNMASK','LOCK2']:
        ls=manifest(orig,lock)
        assert all(hash_file(orig/k)==h for k,h in ls.items()),lock
    sources=j(orig/'SOURCES.json')
    keys={'IT':repo/'calendar/IT2a-n.txt','RF':repo/'calendar/RF1b-er.txt','ZL':repo/'ZL3b-n.txt',
        'paper':asc/'49ron.htm','catalogue':asc/'49q20.htm','margins':repo/'round3-star-geometry/margins.json',
        'heights':repo/'round3-star-geometry/lines.json','glyphs':glyphs,**{f:raw/i['name']for f,i in sources.items()if re.fullmatch(r'f\d+[rv]',f)}}
    assert set(sources)==set(keys)
    for k,p in keys.items():assert hash_file(p)==sources[k]['sha256'],p
    author,terms=input_case(keys['paper'])
    ms={e:raw_rows(keys[e])for e in ['ZL','IT','RF']}
    sm=j(keys['margins']); line=j(keys['heights'])['lines']
    cc,aggregate=votes(orig)
    arr=cc['binary']
    a=j(orig/'colors.json')
    modes=['binary','strict','detail','readerS','readerG']
    for mode, alias in zip(modes,['both','Ronly','detail','readerS','readerG']):
        assert cc[mode]==a['colors'][alias]
    p={e:{}for e in ms}
    for f in sm:
        p['ZL'][f]=paras(ms['ZL'][f]);p['IT'][f]=paras(ms['IT'][f])
        if p['ZL'][f] and [a for a,b,c in ms['RF'][f]]==[a for a,b,c in ms['ZL'][f]]:
            p['RF'][f]=paras(ms['RF'][f],set(p['ZL'][f]))
    cohorts={}
    for f,y in sm.items():
        z,t=p['ZL'][f],p['IT'][f]
        cohorts[f]=dict(stars=len(y),ZL_n=len(z)if z else None,IT_n=len(t)if t else None,
                         same_starts=z is not None and t is not None and list(z)==list(t))
    equal=[f for f,x in cohorts.items()if x['ZL_n']==x['stars']]
    marked=[f for f in equal if int(f[1:-1])>110 and cohorts[f]['same_starts']]
    assert equal==[f for f in sorted(arr)if f not in ('f103r','f108v')]
    assert marked==['f113r','f113v','f115r','f115v']
    orig_tokens=j(orig/'tokens.json')
    phase_data={}
    phase_points=0
    for e in ms:
        for m in ('split','join'):
            # Verify every paragraph, not just aggregate rates, in all 14 photographed faces.
            case={}
            old=orig_tokens[e+'/'+m]['paragraphs']
            for f in arr:
                case[f]=[]
                for s,v in zip(p[e][f].keys(),p[e][f].values()):
                    n=counts(words_para(v,m=='join')); n['start']=s;n['stop']=v[-1][0]
                    case[f].append(n)
                assert [{k:x[k]for k in ('start','stop','n','missing','A','A0','A1','B','B0')}for x in case[f]]==[
                        {'start':x['start'],'stop':x['stop'],'n':x['n'],'missing':x['missing'],**x['counts']}for x in old[f]]
                phase_points+=len(case[f])
            phase_data[e+'/'+m]=case
    ranked=patterns(author['model'],arr['f103r'])
    rgb=[y for y,d in zip(arr['f103r'],sm['f103r'])if d<28+420]
    rgg=[y for y,d in zip(arr['f103r'],sm['f103r'])if d>=28+840]
    edges=[arr['f103r'][:6], arr['f103r'][-6:]]
    named={f:{e:mark_grid(f,arr[f],p[e][f],sm[f],line)for e in ('IT','ZL')} for f in ('f103r','f104r','f108v')}
    orig_named=j(orig/'named.json')
    for f,origins in named.items():
        for e,o in origins.items():
            q=orig_named[f][e+'/split']
            for g, gg in [('all','full'),('near','near'),('nearest','minsum')]:
                assert o[g]['tested']==q[gg]['alignments']
                for k in ('A','A0','B'):
                    if not o[g]['tested']:continue
                    z=q[gg]['scores'][k]['density']
                    assert z['eligible']==o[g][k]['used'] and z.get('positive',0)==o[g][k]['positive']
    extra_orig=j(orig/'extra.json')
    upper={f:{k:eligibility([p[e][f] for e in ms],k,arr[f])for k in ('A','A0')}for f in ('f103r','f104r')}
    for f,u in upper.items():
        for k,row in u.items():
            want=extra_orig[f]['anyEdition'][k]
            assert row['possible']==want['possible']and row['order_best']==want['orderedMin']
            assert row['unordered_floor']==want['unorderedFloor'] and row['always_absent']==want['alwaysMiss']
    end={}
    for e in ms:
        last=list(p[e]['f103r'].values())[-1]
        end[e]={}
        for m in ('split','join'):
            ws=[groups(s,m=='join') for i,s in last]
            z=counts(tuple(w for y in ws for w in y))
            end[e][m]=dict(rows=[i for i,s in last],B_by_line=[counts(q)['B'] for q in ws],per_para=z)
    trial=j(orig/'trial.json')
    measured={}
    for e,data in phase_data.items():
        measured[e]={}
        for f in ('A','A0','A1','B','B0'):
            inp=[(k,arr[k],data[k])for k in marked]
            r=calc_phase(inp,f)
            v=trial[e][f]['groups']['primary']['rotation']
            assert (r['mean'],r['ge'],r['tie'],r['examined'])==(v['actual']['exact'],v['atLeast'],v['tie'],v['trials'])
            measured[e][f]=r
    post={}
    for e in ('ZL/split','IT/split'):
        post[e]={}
        for branch, rr, labs in [('unflagged_versos',marked[1::2],arr),('R-only',marked,cc['strict'])]:
            inp=[(k,labs[k],phase_data[e][k])for k in rr]
            post[e][branch]={m:calc_phase(inp,m)for m in ('A','B')}
    return dict(author=author,input_count=len(keys),cohorts=cohorts,held=marked,equal=equal,
                reader_audit=aggregate,model_matches=ranked,f103r_observed=arr['f103r'],
                gradients={'physical_top':Counter(rgb),'physical_bottom':Counter(rgg),
                           'order':list(map(Counter,edges))},named=named,upper_bound=upper,
                last_para=end,paragraph_counts_audited=phase_points,rotations=measured,posthoc=post,
                examples={f:{e:{m:manuscript_example(ms[e][f],seq,m=='join')for m in ('split','join')}
                    for e in ms}for f,seq in terms.items()})
if __name__=='__main__':
    q=argparse.ArgumentParser()
    q.add_argument('--repo',type=Path,required=True);q.add_argument('--author-cache',type=Path,required=True)
    q.add_argument('--photos',type=Path,required=True);q.add_argument('--glyphs',type=Path,required=True)
    a=q.parse_args()
    print(json.dumps(assess(a.repo/'round49-roncero',a.repo,a.author_cache,a.photos,a.glyphs),
                     indent=2,sort_keys=True,ensure_ascii=False))
