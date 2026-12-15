"""Independent result scoring and exact null, on the pinned Round 44 decoder.
No imports of the author's archive. No files written. Not a new semantic test."""
import csv
import io
import json
import math
import os
import random
import sys
from collections import Counter
from fractions import Fraction
from pathlib import Path

here = Path(__file__).resolve().parent
pack = here.parent / 'round44-two-herbs'
os.chdir(pack)   # Some archived scripts depend on their relative import paths.
sys.path.insert(0, str(pack))
from passage import decode, hum, meta, sigla, ends, ivtff, valid, read, T0, latin, native

def source_names():
    ix = {}
    for row in csv.DictReader(io.StringIO(read('data/Voynich_Botanicals.csv'))):
        items = (x.partition('(')[0].strip().lower() for x in row['Medieval Latin Names'].split(','))
        ix[row['Scientific Name'].strip()] = tuple(x for x in items if x)
    return {f:tuple(sorted({n for sp in d['candidates'] for n in ix.get(sp,())})) for f,d in meta.items()}

def hit(label, words):
    if label in words:
        return True
    return any(
        w.startswith(label[:-k])
        for k in (1,2,3) if len(label)-k>=4
        for w in words
    )

def exact_distribution(matrix,D):
    # Each size k matching of positive edges occurs with probability 1/(D)_k.
    # Entries E[choose(X,k)] determine all probabilities by binomial inversion.
    rows = [v for v in matrix.values() if v]
    rook = [0] * (len(rows)+1)
    def extend(i, occupied):
        if i == len(rows):
            rook[len(occupied)] += 1
        else:
            extend(i+1, occupied)
            for column in rows[i]:
                if column not in occupied:
                    occupied.add(column)
                    extend(i+1, occupied)
                    occupied.remove(column)
    extend(0, set())
    moments = [Fraction(r, math.perm(D,k)) for k,r in enumerate(rook)]
    probs = [sum((-1)**(k-j)*math.comb(k,j)*moments[k] for k in range(j,len(moments))) for j in range(len(moments))]
    assert sum(probs) == 1 and all(p >= 0 for p in probs)
    return rook, [str(x) for x in probs], float(sum(probs[2:])), str(sum(probs[2:]))

def main():
    pages,all_tokens,loc,_ = ivtff()
    pages = {f:t for f,t in pages.items() if len(t)>=5}
    pre,suf,*_ = valid(all_tokens)
    all_names = source_names()
    labels = {f:all_names[f] for f in sorted(pages) if all_names.get(f)}
    assert len(labels)==22 and all(' ' not in a for names in labels.values() for a in names)
    tests = {}
    baseline = {}
    for disable in (False,True):
        traces = {f:{33:{}} if f=='f90r1' else {34:{}} if f=='f96v' else None for f in pages}
        out={f:decode(f,words,pre,suf,traces[f],nohum=disable)[0] for f,words in pages.items()}
        terms={f:{w for w in ws if w} for f,ws in out.items()}
        matrix={f:set(x for x in terms if any(hit(n,terms[x]) for n in names)) for f,names in labels.items()}
        if not disable:
            baseline.update(matrix=matrix, words=out)
        unchanged_matrix=(matrix==baseline['matrix'])
        changed_slots=sum(a!=b for f,w in out.items() for a,b in zip(w,baseline['words'][f]))
        assert unchanged_matrix and (changed_slots>0)==disable
        actual = [f for f,columns in matrix.items() if f in columns]
        assert actual==['f90r1','f96v']
        rng = random.Random(42)
        counts = Counter()
        for k in range(10000):
            columns = rng.sample(list(pages),len(labels))
            counts[sum(x in matrix[f] for f,x in zip(labels,columns))] += 1
        rook,dist,p2,p2_fraction = exact_distribution(matrix,len(pages))
        special = {}
        for f in ('f90r1','f96v'):
            i,d = next(iter(traces[f].items()))
            special[f] = dict(d,position=loc[f][i],folio_pos=i+1,
                    left_pos=loc[f][d['left_i']] if d.get('left_i') is not None else None,
                    right_pos=loc[f][d['right_i']] if d.get('right_i') is not None else None,
                    own_name_set=labels[f],own_match=bool(f in matrix[f]))
        tests[str(disable)]=dict(n_adjustment_cases=len(labels),n_all=len(pages),
                    same_folio=actual, same_hit_matrix_as_default=unchanged_matrix, changed_text_slots_from_default=changed_slots, null_counts=counts, n_at_least_2=sum(n for k,n in counts.items() if k>=2),
                    row_degrees={f:len(c) for f,c in matrix.items() if c},
                    rook_counts=rook, distribution=dist,
                    p_at_least_2_exact=p2,p_at_least_2_exact_fraction=p2_fraction,
                    special=special,
                    emitted_pages={k:sorted(f for f,w in terms.items() if k in w) for k in ('ruta','achillea')})
        if not disable:
            assert sum(n for k,n in counts.items() if k>=2)==943
    panel=hum[meta['f96v']['humoral']]
    assert not ({'achillea','ruta','ortu'} & panel)
    assert (latin('ruta'),latin('ortu'),native('raryct'))==('R-T','R-T',{'R-T':1.0})
    assert 'cho' not in sigla and 'ol' not in ends
    base = list(T0)
    counts = Counter(base)
    assert len(base)==50027 and (counts['ruta'],counts['ortu'])==(30,1)
    denom = sum(a=='quia' and b in dict(counts.most_common(1001)) for a,b in zip(base,base[1:]))
    matching_positions = [i+1 for i,(a,b) in enumerate(zip(base,base[1:])) if (a,b)==('quia','achillea')]
    assert (denom,matching_positions)==(140,[24109,34166])
    outcut={}
    for cut in ('choraryctol','chorary ctol','chor aryctol','chor ary ctol','chororyctol','chorory ctol','chor oryctol','chor ory ctol'):
        alt=cut.split()
        w=pages['f96v']
        assert w[34]=='choraryctol'
        y=decode('f96v',w[:34]+alt+w[35:],pre,suf)[0]
        outcut[cut]=dict(target=y[34:34+len(alt)],count_all_page=y.count('ruta'))
    assert outcut['chor oryctol']['count_all_page']==1 and outcut['chorary ctol']['count_all_page']==0
    return dict(pages=len(pages),slots=sum(map(len,pages.values())),nulls=tests,
                quia_eligible_next=denom,quia_achillea_positions=matching_positions,training_size=len(base),
                fallback=dict(counts={a:counts[a] for a in ('ruta','ortu')},scores={a:20+counts[a]/len(base) for a in ('ruta','ortu')}),
                paired_segmentation=outcut)

if __name__=='__main__':
    print(json.dumps(main(),sort_keys=True,indent=2))
