from norm2 import *
from lxml import html
import math
def article():
    d=html.fromstring(Path(os.environ.get('LF_ART','../lstrong/v38art.html')).read_bytes(),parser=html.HTMLParser(encoding='utf-8'))
    for x in d.xpath('//script|//style'):x.drop_tree()
    s=' '.join(d.text_content().split())
    r=re.findall(r'19\.(\d+)\. MÓDULO [^:]+: (f[^\s]+) EVA: (.*?) Valores literales token a token: (.*?) Traducción literal LFV-X:',s[s.index('19.1. MÓDULO'):s.index('20. VERIFICACIÓN INTERNA S2:')])
    assert len(r)==10 and [int(q[0])for q in r]==list(range(1,11))
    assert all(len(x.split())==len(y.split())for n,k,x,y in r)
    assert hc(''.join(f'{n}\t{k}\t{x}\t{y}\n'for n,k,x,y in r))=='f9e2ecbcf040875078b4fe7cadb7905348a441208c425cebbd8c2d4e1a5292bc'
    tst=''.join(f'{k}\t{x}\t{y}\n'for n,k,x,y in r[6:])
    assert hc(tst)=='9e6f887d052404c3b7efeed4a8254de70700fc1b59306c1f81dcc6d951e60cee'
    # Independently extracted table folded the final target across a physical line;
    # initial TSV ends one word early; cross-check its hash, preserving the discrepancy.
    assert hc(tst.removesuffix(' forma\n')+'\n') in Path('LOCK').read_text()
    return [(int(n),k,tuple(x.split()),tuple(y.split()))for n,k,x,y in r]
def lexical(t):
    c=Counter(x for a in t.values()for x in a)
    faces=defaultdict(set);loc=defaultdict(lambda:[0]*4)
    for k,a in t.items():
        for j,w in enumerate(a):
            faces[w].add(k.split('.')[0])
            h=3 if len(a)==1 else 0 if j==0 else 2 if j==len(a)-1 else 1
            loc[w][h]+=1
    return dict(counts={w:[c[w],len(faces[w])]for w in S['qfreq']},positions={w:loc[w]for w in S['qpos']},
                core_spellings={w:c[w]for w in S['roles_with_counts']})
def census():
    m=S['material'];part=[v for k,v in m.items()if k!='total']
    sums=list(map(sum,zip(*part)))
    pNo=m['total'][0]
    before_sol=sum(v[0]for k,v in m.items()if k not in ('total','insumo'))
    return dict(material_report=m['total'],minimum_if_disjoint=sums,before_sol=before_sol,extra_types=sums[0]-pNo,
                grand_total_report=[238+2+pNo,2935+849+214+m['total'][1]],grand_min=[238+2+sums[0],2935+849+214+sums[1]])
def permscore(pred,gold):
    # exact hist of correct covered slots under every permutation of token
    # identities within one line. Equal glosses remain distinguishable positions.
    n=len(gold)
    assert n==len(pred)
    @lru_cache(None)
    def z(i):
        j=i.bit_count()
        if j==n:return Counter({0:1})
        r=Counter()
        for a,g in enumerate(gold):
            if i>>a&1:continue
            for k,v in z(i|1<<a).items():r[k+int(pred[j]==g)]+=v
        return r
    hist=z(0);assert sum(hist.values())==math.factorial(n)
    return Counter(dict(sorted(hist.items())))
def score_rows(t,r):
    results=[]
    for n,k,x,y in r:
        native=t.get(k,())
        exact=native==x; decoded=tuple(S['anchors'].get(w,'?')for w in native)
        pos=[i+1 for i in range(len(y))if i<len(native) and native[i]==x[i] and decoded[i]!='?']
        # Require full row eligibility for credited score.
        hits=sum(decoded[j-1]==y[j-1]for j in pos) if exact else 0
        z={'item':n,'row':k,'author_words':len(x),'native_words':len(native),'exact':exact,'mapped':len(pos)if exact else 0,'credited':hits,
           'positions':pos if exact else [],'all_correct':hits==len(x)}
        if exact:
            z['placebo']=permscore(decoded,y)
        results.append(z)
    totals={}
    for label,q in [('exposed',results[:6]),('unseen',results[6:])]:
        hist=Counter({0:1})
        for ans in q:
            if 'placebo'not in ans:continue
            d=Counter()
            for b,u in hist.items():
                for v,h in ans['placebo'].items():d[b+v]+=h*u
            hist=d
        v={kn:sum(a[kn]for a in q)for kn in ('author_words','exact','mapped','credited','all_correct')}
        v['perms']=sum(hist.values());v['perms_hitting_or_beating']=sum(w for j,w in hist.items()if j>=v['credited'])
        totals[label]=v
    win,seq=S['standalone_witness'];s=tuple(seq.split());w=t.get(win,())
    return dict(items=results,totals=totals,window_1based=[i+1 for i in range(len(w))if w[i:i+len(s)]==s])
def main():
    met=json.loads(Path('norm2.json').read_text())
    assert sha256(Path('norm2.json').read_bytes()).hexdigest()in Path('FIT2').read_text()
    assert met['all_winners']==['bbfjb']
    r=article()
    u={}
    for ed in editions:
        v=parse(ed,'bbfjb')
        u[ed]={'native':score_rows(v,r),'word_checks':lexical(v),'full_loci':len(v),'empty_loci':[k for k,x in v.items()if not x],
               'metadata':score(v)['metadata']}
    tests={}
    for option in grid:
        matches=[]
        for n,k,x,y in r:
            if words(raw('ZL')[0][k],option)==x:matches.append(n)
        tests[option]=matches
    A=Counter(k for n,k,x,y in r[6:]for k in x)
    F=set(k for n,k,x,y in r[:6]for k in x)
    print(json.dumps(dict(fit_met=met['candidates']['bbfjb'],typed=census(),per_edition=u,grid_matches=tests,
        known_vs_example_unseen=dict(from_first_six=sum(v for k,v in A.items()if k in F),additional_from_independent_earlier_text=sum(v for k,v in A.items()if k not in F and k in S['anchors']),unmapped=sum(v for k,v in A.items()if k not in S['anchors']))),indent=2))
if __name__=='__main__':main()

