"""Frozen all-P exact-spelling transfer on a second physical bifolium; no gloss inferred."""
import json,sys,hashlib,re,itertools,collections
from pathlib import Path
from fractions import Fraction as F
here=Path(__file__).resolve().parent
cwd=here.parent/'round4-register-bridge'
def sha(x):return hashlib.sha256(x.read_bytes()).hexdigest()
assert sha(cwd/'bridge.py')=='2deb728a3f28f1c8de37c163c60c3b51f320abcb331bd100943c08385d3fae17'
assert sha(cwd/'audit.json')=='223ca9ec352fe4532e47f5a6a626b4611578c7ae1ff3e7e303eef3440d1fafdd'
sys.path.insert(0,str(cwd))
from bridge import line_words,shape,strip,write,IVTFF,check,EDITION,getgroups
PANEL=['f67r2','f67v2','f68r1','f68r2','f68v3']
TYPE=['A','C','A','A','C']
def training():
    records=json.loads((cwd/'audit.json').read_text())['agreement_loci']['all_paragraphs']
    return sorted(set(q['query']for i,r in enumerate(records)for q in r['queries']if i in q['exact']))
def lines(D,f):
    props={};locs={}
    for s in check(D/f,IVTFF[f]).read_text('latin1').splitlines():
        h=re.fullmatch(r'<(f(?:67|68)[rv][123])>\s*<!([^>]+)>',s)
        if h:props[h[1]]=dict(re.findall(r'\$(\w)=([^ >]+)',h[2]))
        y=re.fullmatch(r'<((f(?:67|68)[rv][123])\.\d+),.(\w\w)>\s*(.*)',s)
        if y:
            loc,p,t,raw=y.groups()
            assert loc not in locs
            locs[loc]=(p,t,raw)
    return locs,props
def inventories(D):
    parsed={f:lines(D,f)for f in IVTFF}
    ref,props=parsed[EDITION];inv={};notes={}
    source={p:collections.Counter(t for l,(k,t,s)in ref.items()if k==p)for p in props}
    elig=[p for p,ty in source.items()if set('PL')<={t[0]for t in ty}]
    assert len(source)==10 and elig==PANEL and [props[p]['I']for p in PANEL]==TYPE
    assert all(props[p]['H']=='4'and getgroups()[p]['bifolium']=='I/1'for p in PANEL)
    for f,(records,_)in parsed.items():
        docs={k:dict(labels={},body={}) for k in PANEL}
        ignored=collections.Counter()
        for loc,(k,t,raw)in ref.items():
            if k not in PANEL or t[0]not in 'PL':continue
            if loc not in records or records[loc][1][0]!=t[0]:
                ignored['missing_or_changed_'+t[0]]+=1;continue
            text=records[loc][2];d=docs[k]
            if t.startswith('L'):
                a=shape(strip(text))
                if len(a)<5:ignored['short_unclear_multi']+=1;continue
                if a in d['labels']:ignored['repeat']+=1;continue
                d['labels'][a]=loc
            else:d['body'][loc]=collections.Counter(a for a in line_words(text)if len(a)>=4)
        inv[f]=docs;notes[f]=dict(ignored)
    combined={}
    for p in PANEL:
        ds=[d[p]for d in inv.values()]
        labels={w:loc for w,loc in ds[0]['labels'].items()if all(d['labels'].get(w)==loc for d in ds)}
        body={};common=set.intersection(*(set(d['body'])for d in ds))
        for loc in sorted(common):
            C=ds[0]['body'][loc].copy()
            for d in ds[1:]:C&=d['body'][loc]
            body[loc]=C
        combined[p]=dict(labels=labels,body=body)
    return inv,combined,source,notes
def permutation(M,mode):
    diag=sum(row[i]for i,row in enumerate(M))
    cand=[j for j in itertools.permutations(range(5))if mode=='all'or[TYPE[x]for x in j]==TYPE]
    scores=[sum(row[j]for j,row in zip(indices,M))for indices in cand]
    assert len(scores)==(120 if mode=='all' else 12)
    n=len(cand);u=sum(x>=diag for x in scores);top=max(scores)
    return dict(observed=float(diag),expected=float(sum(scores)/n),ge=u,n=n,p=u/n,
                maximum=float(top),max_ge=scores.count(top),best_possible_p=scores.count(top)/n)
def summary(ds,learned,plant=False):
    packets=[list(ds[p]['labels'].items())for p in PANEL];bodysets=[];descr=[]
    for p,packet in zip(PANEL,packets):
        b=ds[p]['body'];terms=collections.defaultdict(list)
        for k,c in b.items():
            for w in c:terms[w].append(k)
        n=len(terms)
        if plant and packet:terms[packet[0][0]].append('planted')
        bodysets.append(terms)
        descr.append(dict(panel=p,labels=len(packet),prose_types=n,
                          prose_tokens=sum(sum(c.values())for c in b.values()),rows=len(b),added_types=len(terms)-n))
    m=[];present=[];all_forms=set();samples=[]
    for i,packet in enumerate(packets):
        votes=[F(0)]*5
        for word,loc in packet:
            all_forms.add(word)
            js=[j for j,inv in enumerate(bodysets)if word in inv]
            for j in js:votes[j]+=F(1,len(js)*len(packet))
            if i in js:present.append((i,word))
            samples.append(dict(label=word,loc=loc,Q13=word in learned,exact={PANEL[j]:bodysets[j][word]for j in js}))
        m.append(votes)
    seen={w for _,w in present}
    eligible=set(learned)&all_forms
    return dict(rows=descr,labels_total=len(samples),own_hits=len(present),distinct_matches=sorted(seen),
       distinct_panels=len(set(i for i,_ in present)),earlier_spellings_also_labelled=sorted(eligible),
       earlier_spellings_matched=sorted(set(learned)&seen),new_spellings_matched=sorted(seen-set(learned)),
       all_panels=permutation(m,'all'),same_figure_type=permutation(m,'typed'),assignments=samples,
       matrix=[[str(x)for x in row]for row in m],last_panel_unique=(all(m[4][4]>m[4][j]for j in range(4))))
def main(D):
    inv,both,source,notes=inventories(D);old=training()
    A=summary(both,old);Z=summary(inv[EDITION],old);control=summary(both,old,True)
    passed=(A['all_panels']['p']<=.05 and len(A['distinct_matches'])>=3 and A['distinct_panels']>=3
            and Z['all_panels']['observed']>Z['all_panels']['expected'])
    out=dict(panels=PANEL,types=TYPE,all_id_counts=source,omissions=notes,Q13_training=old,
             agreed=A,ZL_only=Z,planted=control,passes=passed)
    write(here/'results.json',out)
    for key in ('agreed','ZL_only','planted'):
        v=out[key]
        print(key,v['labels_total'],v['own_hits'],v['distinct_matches'],v['distinct_panels'],v['earlier_spellings_also_labelled'],v['earlier_spellings_matched'],v['all_panels'],v['same_figure_type'],v['last_panel_unique'])
    print('success',passed)
if __name__=='__main__':main(Path(sys.argv[1]))
