from norm2 import *
import sys
from itertools import permutations
from statistics import median
# R5 historical known-answer control; independent register transcription.
sys.path.insert(0,str(root/'round5-steno'))
for fn in ('decode.py','PASINI.txt','R1.txt','R2.txt'):verified(root/'round5-steno'/fn)
import decode as st
H='4d03788821b4db8f32f8c0c602bf9b58e9b311412401100d9a1c023330b79df5'
vispath=Path('control-visible.txt')
def reg():
    if not vispath.exists():
        st.REF=alt/'ducal'
        ref=''.join(st.plain()['visible'])
        assert hc(ref)==H
        return ref
    ref=vispath.read_text().strip()
    assert hc(ref)==H
    return ref
def sig(s):return sorted(Counter(zip(s,s[1:])).values())
def compute():
    seq=verified(root/'round5-steno/PASINI.txt')
    pres=[st.KEY[st.ABC.index(c)+1]for c in seq if c in st.ABC]
    freqs=Counter(c for c in pres if len(c)==1)
    sel=sorted(freqs,key=lambda w:(-freqs[w],w))[:7]
    register=reg()
    dec=[''.join(st.KEY.get(i,'?')for i in sum(r,[]))for r in st.ro()]
    gold=[st.semi(q,register)for q in dec]
    assert gold==[st.dyn(q,register)[:2]for q in dec]
    counts=[sig(q)for q in dec];scores=[];duplicates=[]
    for order in permutations(sel):
        tau=str.maketrans(''.join(sel),''.join(order))
        changed=[q.translate(tau)for q in dec]
        assert [sig(q)for q in changed]==counts
        scores.append([st.semi(q,register)[0]for q in changed])
    assert scores[0]==[g[0]for g in gold]
    readers=[]
    for j,ds in enumerate(zip(*scores)):
        readers.append(dict(obs=len(dec[j]),raw=gold[j],best=min(ds),hist=sorted(Counter(ds).items()),median=median(ds),
            ties=sum(d==gold[j][0]for d in ds),better=sum(d<gold[j][0]for d in ds),different=sum(d!=gold[j][0]for d in ds)))
    print(json.dumps(dict(reference=H,nref=len(register),selected={w:freqs[w]for w in sel},nperm=len(scores),
                     invariant_bigrams=len(scores),score_digest=hc(json.dumps(scores)),readers=readers),indent=1))
if __name__=='__main__':compute()
