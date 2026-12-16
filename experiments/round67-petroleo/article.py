"""Position commitments to the author's text. No published excerpt reproduced."""
import hashlib,json,sys
from pathlib import Path
def sample(q):
    targets='dar peedol @peedol peedain @peedain opeedain opchdain pchdol opchdol otey oleey oleeey eeedain'.split()
    out={}
    for f,v in q.items():
        c,l=v['c'],v['l']
        out[f]={'lengths':[len(c),len(l)],'sha256':[hashlib.sha256(' '.join(z).encode()).hexdigest() for z in (c,l)],'hits':{w:[i+1 for i,q in enumerate(c) if q==w] for w in targets if w in c}}
        if len(c)==len(l):out[f]['aligned']={str(i+1):l[i] for i,w in enumerate(c) if w in targets}
    return out
if __name__=='__main__':print(json.dumps(sample(json.load(sys.stdin)),ensure_ascii=False,indent=2))
