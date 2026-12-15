from collections import defaultdict,Counter
from test import parse, slots, clean, x2, x3
import re,json,itertools

chosen={'otal','otaly','okaiin'}
def audit(x,mode,single):
    h,z=parse(x)
    hand={m[1]:m[2] for m in re.finditer(r'^<(f\w+)>[^\n]*\$H=(\w)',x,re.M)}
    pro=defaultdict(list);lab=defaultdict(list); other=defaultdict(list)
    for k,(f,t,raw) in z.items():
        a=slots(raw,mode)
        if h[f] in ('B','P') and t[1]=='L':
            if single and (len(a)!=1 or not clean(a[0])): continue
            lab[h[f]].extend((w,k) for w in a if clean(w))
        if h[f] not in ('B','P')and t[1]=='P':
            pro[f].extend((w,k) for w in a if clean(w))
        if (h[f] in ('B','P') and t[1]=='L') or (f=='f58r' and t[1]=='P'): other[k]=a
    common=set(w for w,k in lab['B'])&set(w for w,k in lab['P'])
    def filterwords(t):
        a=[(w,k)for w,k in t if w in common];order=list(dict.fromkeys(w for w,k in t if w in chosen))
        return {'c':a,'first_order_of_author_words':order}
    core={a:filterwords(b) for a,b in [*lab.items(),('58r',pro['f58r']),('58v',pro['f58v'])]}
    src=core['58r']['first_order_of_author_words']
    for group in core.values():
        if len(src)==3 and len(group['first_order_of_author_words'])==3:
            d=[src.index(w)for w in group['first_order_of_author_words']]
            group['inversions_to_58r']=sum(a>b for a,b in itertools.combinations(d,2))
    summary={'label_counts':{k:[len(v),len(set(w for w,j in v))]for k,v in lab.items()},
      'common':sorted(common),'orders':core}
    tar='f58r'; types={f:list(dict.fromkeys(w for w,k in v))for f,v in pro.items()}
    def row(f):
        typ=types[f];n=min(len(typ),len(types[tar])); words=[w for w,k in pro[f]]
        return {'p':f,'I':h[f], 'H':hand.get(f,'?'),'tokens':len(words),'types':len(typ),
            'M_intersection':sorted(common.intersection(typ)),'G_count':len(common.intersection(typ)),
            'G_tokens':sum(w in common for w in words),'named_count':len(chosen.intersection(typ)),
            'named_tokens':sum(w in chosen for w in words),
            'paired_G':[len(common.intersection(z[:n])) for z in (types[tar],typ)]}
    R={f:row(f) for f in pro}; t=R[tar]
    compare=[v for f,v in R.items()if f!=tar]
    def control(g):
        return {'n':len(g),'G_counts':Counter(v['G_count']for v in g),
          'named_counts':Counter(v['named_count']for v in g),
          'atleast':{k:[v['p']for v in g if v[k]>=t[k]]for k in ('G_count','G_tokens','named_count','named_tokens')},
          'paired_equal_count':Counter('f58r-higher'if v['paired_G'][0]>v['paired_G'][1]else 'f58r-lower'if v['paired_G'][0]<v['paired_G'][1] else 'tie'for v in g)}
    summary['target']=t
    summary['same_hand_and_layout']=control([v for v in compare if v['I']=='S' and v['H']=='3'])
    summary['similar_tokens']=control([v for v in compare if .75*t['tokens']<=v['tokens']<=1.25*t['tokens']])
    summary['all']=control(compare)
    if not single and mode=='strict': summary['rows']=R
    def relations(gloss):
        co=[];adj=[]
        for k,a in other.items():
            if 's'in a and set(a).intersection(gloss):
                co.append(k)
                if any((u=='s'and v in gloss) or (v=='s'and u in gloss)for u,v in zip(a,a[1:])):adj.append(k)
        return {'same_locus':co,'adjacent':adj}
    summary['s_common']=relations(common);summary['s_author']=relations(chosen)
    return summary
print(json.dumps({name:{mode+('_single' if s else ''):audit(x,mode,s)for s in (False,True) for mode in ('strict','split','join')}for name,x in [('ZL2b',x2),('ZL3b-n',x3)]},ensure_ascii=False,sort_keys=True,indent=2))
