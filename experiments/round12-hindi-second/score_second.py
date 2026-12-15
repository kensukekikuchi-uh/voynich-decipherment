"""Exact answer-column check; no simulated Persian translation."""
from propose import *
from native import CODES,FILES,load
import random,re,unicodedata,math
from collections import Counter
def read_cells(doc):
    for page,c in [(23,23),(24,17)]:
        p=doc[page-1];sep=order(p)
        assert len(sep)==c+2
        chars=[(round(a['origin'][1],1),round(a['origin'][0],1),a['c']) for b in p.get_text('rawdict',flags=0)['blocks'] for l in b.get('lines',[]) for s in l['spans'] for a in s['chars'] if 199.4 < a['origin'][0] <275.8]
        for j in range(1,len(sep)-1):
            filtered=sorted([(y,-x,a) for y,x,a in chars if sep[j]<y<sep[j+1]])
            groups=collections.defaultdict(list)
            for y,nx,a in filtered:groups[y].append((nx,a))
            lines=[''.join(a for nx,a in gg) for y,gg in groups.items()]
            yield f'{page}.{j:02d}',lines

def rank_answer(raw):
    def val(c):
        if c in CODES:return CODES[c]
        if c.isspace() or unicodedata.category(c)[0] in ('P','M','C'):return None
        return '?'
    return '.'.join(x for c in unicodedata.normalize('NFKC',raw) if (x:=val(c)))
def targets(doc):
    for label,lines in read_cells(doc):
        raw=' '.join(lines).strip()
        options=[rank_answer(a) for a in re.split('[(=]',raw)]
        assert all(options)
        yield label,options
def get_rows(root):
    runs={c:hashlib.sha256((HERE/c).read_bytes()).hexdigest() for c in ['PLAN.md','propose.py','prediction.json']}
    assert hashlib.sha256((HERE/'PRIOR.sha256').read_bytes()).hexdigest()=='a3da29fb605373154d4b2097a4dcce547d536752f6267cb65abfea608d2918ef'
    assert all(h+'  '+c in (HERE/'PRIOR.sha256').read_text().splitlines() for c,h in runs.items())
    doc=document(root/'18404417.pdf')
    ans=dict(targets(doc))
    rows=json.loads((HERE/'prediction.json').read_text())
    assert len(ans)==len(rows)==40
    for r in rows:
        label=r['id'];ty=ans[label]
        r['target']=ty[0]
        if len(ty)>1:r['other_printed_forms']=ty[1:]
        r['exact']=[n for n in 'ABC' if r[n]==ty[0] and '?' not in ty[0]]
    return rows
def table_stats(rows):
    def summarize(q):
        return {'n':len(q),'hits':{c:sum(c in r['exact'] for r in q) for c in 'ABC'}, 'gain_B':[r['id'] for r in q if 'B' in r['exact'] and 'A' not in r['exact']], 'loss_B':[r['id'] for r in q if 'A' in r['exact'] and 'B' not in r['exact']], 'gain_C':[r['id'] for r in q if 'C' in r['exact'] and 'B' not in r['exact']], 'loss_C':[r['id'] for r in q if 'B' in r['exact'] and 'C' not in r['exact']]}
    return {'overall':summarize(rows),'changed':summarize([r for r in rows if r['A']!=r['B']]),
        'new_shape':summarize([r for r in rows if r.get('seen_chart')==[]]),'new_rank':summarize([r for r in rows if r.get('seen_raw_rank')==[]]),
        'new_shape_changed':summarize([r for r in rows if r['A']!=r['B'] and r.get('seen_chart')==[]]), 'new_rank_changed':summarize([r for r in rows if r['A']!=r['B'] and r.get('seen_raw_rank')==[]]),
        'unverified_prediction':[r['id'] for r in rows if '?' in r['A']], 'unverified_target':[r['id'] for r in rows if '?' in r['target']],
        'all_clear':summarize([r for r in rows if '?' not in r['A']+r['target']])}
def permutation(rows):
    # Unknown source length parked outside permutation; still a failure in the 40. Unknown target retained, counted as mismatch in any permutation.
    q=[r for r in rows if r['B']!='?'];n=len(q)
    groups=collections.defaultdict(list)
    for i,r in enumerate(q):groups[len(r['B'].split('.'))].append(i)
    def exact(seq):
        return [sum(q[i][x]==s for i,s in enumerate(seq)) for x in 'ABC']
    def test(target):
        obs=exact(target)
        av=[sum(sum(q[i][x]==target[j] for i in g for j in g)/len(g) for g in groups.values()) for x in 'ABC']
        rng=random.Random(18404417);hist=[Counter() for _ in 'ABC']
        it=math.prod(math.factorial(len(g)) for g in groups.values())
        assert it>9999
        for _ in range(9999):
            ans=target[:]
            for group in groups.values():
                g=group[:];rng.shuffle(g)
                for i,j in zip(group,g):ans[i]=target[j]
            for h,s in zip(hist,exact(ans)):h[s]+=1
        return {c:{'observed':a,'null_mean':v,'randomized_ge':sum(m for j,m in h.items() if j>=a),'draws':9999,'histogram':dict(sorted(h.items()))} for c,a,v,h in zip('ABC',obs,av,hist)}
    return {'n':n,'strata':{k:len(v) for k,v in sorted(groups.items())},'observed_targets':test([r['target'] for r in q]),'artificial_from_B':test([r['B'] for r in q])}
def pairs(root):
    old=source(root/'11180632.pdf');doc=document(root/'18404417.pdf')
    samples0=dict(signs(old,35));sel=samples0['35.08'];new=dict(samples(doc))['24.15'];k0=templ(old);k=vkey(doc)
    assert len(sel)==len(new)==3
    s0=sigmap(old,32,k0);s=sigmap(doc,22,k)
    assert [s0[i] for i in sel]==[s[i] for i in new]
    old_ans=(HERE.parent/'round11-abjad-transfer'/'targets.tsv').read_text().splitlines()
    assert '35.08\t7.5.1.8\t-' in old_ans
    return {'old_35.08':sel,'new_24.15':new,'chart_positions':[s0[i] for i in sel],
            'old_first':'.'.join(RANKS[k0[i]].split('/')[0] for i in sel),
            'new_first':rank_model(new,k,'A'),'new_shift':rank_model(new,k,'B')}
def run(root):
    rows=get_rows(root)
    return {'tables':table_stats(rows),'order':permutation(rows),'f115r':pairs(root),'rows':rows}
if __name__=='__main__':print(json.dumps(run(Path(sys.argv[1])),indent=1))
