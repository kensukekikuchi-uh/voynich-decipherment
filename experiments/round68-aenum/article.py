"""Recheck position commitments without exposing the article or whole excerpts."""
import hashlib,json,sys
def sample(q):
    targets=('lol','lain','@keey','keey')
    out={}
    for f,v in q.items():
        c,l=v['c'],v['l']
        out[f]={'lengths':[len(c),len(l)],'sha256':[hashlib.sha256(' '.join(z).encode()).hexdigest() for z in (c,l)],'hits':{w:[i+1 for i,q in enumerate(c) if q==w] for w in targets if w in c}}
        if len(c)==len(l):
            out[f]['aligned']={str(i+1):l[i] for i,w in enumerate(c) if w in targets}
    for f,a,b in [('f83r',0,15),('f37r',53,62)]:
        out[f]['anchor_joined_at_to_o']=hashlib.sha256(''.join(q[f]['c'][a:b]).replace('@','o').encode()).hexdigest()
        out[f]['anchor_sha']=[hashlib.sha256(x.encode()).hexdigest() for x in q[f]['c'][a:b]]
    return out
if __name__=='__main__': print(json.dumps(sample(json.load(sys.stdin)),indent=2,ensure_ascii=False))
