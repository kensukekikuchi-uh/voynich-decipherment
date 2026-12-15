"""Cross-validate the dynamic prefix bound against a finite brute force on *every* 1–3 line
distinct-input set formed from lengths 1–3 over a binary alphabet. Do not infer a paper-wide result from QA."""
from tree import *
def brute(streams,cap):
    vocab={s[i:j] for s in streams for i in range(len(s))for j in range(i+1,len(s)+1)}
    out=set()
    for k in range(1,cap+1):
        for possible in itertools.combinations(vocab,k):
            if any(x.startswith(y)for x in possible for y in possible if x!=y):continue
            chosen=set();ok=True
            for s in streams:
                while s:
                    p=next((u for u in possible if s.startswith(u)),None)
                    if p is None:ok=False;break
                    chosen.add(p);s=s[len(p):]
                if not ok:break
            if ok:out.add(frozenset(chosen))
    return out
def main():
    universe=[''.join(z)for k in range(1,4)for z in itertools.product('ab',repeat=k)]
    tests=0
    for size in (1,2,3):
        for text in itertools.combinations(universe,size):
            r=[Row('f',str(i),'O','train',s,'L','R',tuple())for i,s in enumerate(text)]
            for cap in (1,2,3):
                expected=brute(text,cap)
                check=walk(r,cap=cap)
                found={frozenset(variant['leaf']) for variant in check['solutions']}
                assert expected==found and len(found)==len(check['solutions']),(text,cap,expected,found)
                tests+=1
    print('Exhaustive binary-grammar comparison:',tests,'tests passed')
if __name__=='__main__':main()

