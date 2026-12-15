#!/usr/bin/env python3
"""Post hoc: remove all copies of training plaintext words, not only training pages.
For lexical ranks use all 6! or 7! permutations, including the observed mapping.
For survival in other transcriptions, each uses its own matching spellings.
"""
import sys
sys.dont_write_bytecode=True
import transfer as T
import rubrics as R
from collections import Counter
import itertools,math,statistics,json
def quality(decoded,omit,letters,ref):
    # mask before transforming. Also remove training words from reference vocabulary.
    x=Counter({w:c for w,c in decoded.items() if w not in omit})
    wref=set(ref)-omit
    c=sum(n for w,n in x.items() if w in wref)
    nm=sum(x.values())
    def score(keys):
        tab=str.maketrans(''.join(letters),''.join(keys))
        return sum(n for w,n in x.items() if w.translate(tab) in wref)
    result=[score(keys) for keys in itertools.permutations(letters)]
    q=Counter()
    for w,n in x.items():
        for j,a in enumerate(w):
            if a=='q':q[w[j+1] if j+1<len(w) else '$']+=n
    return dict(n=nm,attested=c,n_forms=len(x),attested_forms=sum(w in wref for w in x),
      match_ratio=round(c/max(1,nm),6),better=sum(v>c for v in result),as_good=sum(v>=c for v in result),
      n_perm=len(result),mean=round(statistics.mean(result),4),best=max(result),
      top_attested=sorted(((w,n) for w,n in x.items() if w in wref),key=lambda p:(-p[1],p[0]))[:6],
      top_unattested=sorted(((w,n) for w,n in x.items() if w not in wref),key=lambda p:(-p[1],p[0]))[:6],
      q_follow=q)
def main():
    ref=Counter(T.physica());celsus=Counter(T.celsus(5)+T.celsus(6))
    records=json.loads((R.H/'crosscheck.json').read_text())['tests']['split0_unit2_bi0_skip0']['end']['consistent']
    held={103,116,105,114,108,111}
    result={}
    for name in R.TRANS:
        lines=R.parse(name,False)
        table={}
        for one,two,x,y,ph,pairs in records:
            key=dict(pairs);letters=sorted(set(key.values()))
            decode=lambda w:''.join(key.get(x,'?') for x in w)
            src=[tuple(R.eva(w,2) for w in lines[loc][-1][-2:]) for loc in [one,two]]
            observed=[' '.join(decode(w) for w in words) for words in src]
            stored=Counter()
            for loc,(p,begin,end,raw) in lines.items():
                if p=='f116v' or int(p[1:-1]) not in held:continue
                for w in raw:
                    a=R.eva(w,2)
                    if len(a)>=3 and set(a)<=key.keys():stored[decode(a)]+=1
            omit=set(ph.split())
            allq=dict(n=sum(stored.values()),attested=sum(n for w,n in stored.items() if w in ref),
                      reused=sum(n for w,n in stored.items() if w in omit and w in ref))
            table[ph]=dict(predicted=observed,both=all(w==ph for w in observed),
                          original=allq,transfer=quality(stored,omit,letters,ref))
            if name==R.TRANS[0]:
                control=Counter({w:n for w,n in celsus.items() if len(w)>=3 and set(w)<=set(letters)})
                table[ph]['control']=quality(control,omit,letters,ref)
            t=table[ph]['transfer']
            print(name,ph,observed,t['attested'],t['n'],t['as_good'],t['n_perm'],flush=True)
        result[name]=table
    return result
if __name__=='__main__':
    (R.H/'no-crib.json').write_text(json.dumps(main(),indent=2)+'\n')

