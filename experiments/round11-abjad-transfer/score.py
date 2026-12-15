"""Projection vs blind ranks, plus revision check. See PLAN.md."""
from predict import *
import random,csv
from fractions import Fraction
HERE=Path(__file__).resolve().parent
V3='https://zenodo.org/records/11206387/files/H-Aboulfotouh-Decoding-MS-408-2024%5BV3%5D.pdf'
V3SHA='aafbd9d9cd309938a1f7167b4584cbddba24826dd6aa0d05ab1116dd9de0d609'
def revision(path,fetch):
    if not path.exists() and fetch:
        b=subprocess.check_output(['curl','-fsSL','--proto','=https','--proto-redir','=https','--max-time','125',V3])
        assert sha(b)==V3SHA
        path.parent.mkdir(exist_ok=True,parents=True)
        path.write_bytes(b)
    assert sha(path.read_bytes())==V3SHA
    return fitz.open(path)
def rows(name):
    with (HERE/name).open() as f:return list(csv.DictReader(f,delimiter='\t'))
def main():
    target=rows('targets.tsv')
    pred=rows('prediction.tsv')
    assert len(target)==len(pred)==34
    assert [x['id'] for x in target]==[x['id'] for x in pred]
    assert all(x['first']!='?' and y['abjad'] not in ['','?'] for x,y in zip(pred,target))
    layer=['first','permitted','sensitivity']
    lookup={x['xref']:x['type'] for x in rows('masks.tsv')}
    copies=collections.Counter(lookup[ref] for x in pred for ref in x['objects'].split(','))
    copyn=collections.Counter(max((lookup[z] for z in x['objects'].split(',')),key=['object','mask','visual','unknown'].index) for x in pred)
    strata=collections.defaultdict(list)
    for i,x in enumerate(pred):strata[len(x['first'].split('.'))].append(i)
    metrics={'occurrences':copies,'worst_per_row':copyn,'strata':{k:len(v) for k,v in sorted(strata.items())}}
    def test(ys):
        rng=random.Random(11180632)
        passes=[[[int(y in x[field].split('/')) for y in ys] for x in pred] for field in layer]
        def score(q):return [sum(mat[i][j] for i,j in enumerate(q)) for mat in passes]
        hits=score(range(len(pred)))
        expected=[sum(Fraction(sum(mat[i][j] for i in g for j in g),len(g)) for g in strata.values()) for mat in passes]
        totals=[[] for _ in layer]
        for n in range(9999):
            q=list(range(len(pred)))
            for k,g in sorted(strata.items()):
                z=g[:];rng.shuffle(z)
                for i,j in zip(g,z):q[i]=j
            for dst,number in zip(totals,score(q)):dst.append(number)
        out={}
        for t,f in enumerate(layer):
            out[f]={'hits':hits[t],'rows':len(pred),'null_mean':str(expected[t]),'draws':len(totals[t]),'null_max':max(totals[t]),'upper_p':(1+sum(b>=hits[t] for b in totals[t]))/(1+len(totals[t])),'miss_ids':[x['id'] for i,x in enumerate(pred) if not passes[t][i][i]],'variable_strata':[k for k,g in sorted(strata.items()) if any(len({passes[t][i][j] for j in g})>1 for i in g)]}
        return out
    metrics['blind']=test([x['abjad'] for x in target])
    metrics['pipeline_positive']=test([x['first'] for x in pred])
    if len(sys.argv)>1:
        doc=revision(Path(sys.argv[1]),'--fetch' in sys.argv)
        key=templ(doc);rr=signs(doc,34)+signs(doc,35)
        assignment,log=classify(doc,key,[n for _,r in rr for n in r])
        named={z[0]:z[1] for z in log}
        differences=[]
        for (row,refs),p in zip(rr,pred):
            assert row==p['id']
            ranks=rankset(tuple(assignment[x] for x in refs),key)
            if p['first']!=ranks[0] or p['permitted']!='/'.join(ranks):differences.append([row,ranks])
        metrics['v3_prediction_check']={'n_rows':len(rr),'differs':differences,'occurrences':collections.Counter(named[z] for _,r in rr for z in r)}
    print(json.dumps(metrics,indent=2,sort_keys=True))
if __name__=='__main__':main()
