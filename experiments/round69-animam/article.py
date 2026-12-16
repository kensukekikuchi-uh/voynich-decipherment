"""Hash the existing article panels; extract only occurrences of named targets."""
import json,hashlib,sys
def sha(v):return hashlib.sha256(v.encode()).hexdigest()
def sample(d):
    names=('eseor','eseory','tal','tol','@tal','@tol')
    out={}
    for f,v in d.items():
        c,l=v['c'],v['l']
        row={'lengths':[len(c),len(l)],'sha256':[sha(' '.join(q)) for q in (c,l)],
          'hits':[[i+1,w] for i,w in enumerate(c) if w in names]}
        if len(c)==len(l):
            row['mapped']=[[i+1,g,y] for i,(g,y) in enumerate(zip(c,l)) if g in names or y.lower() in ('animam','animum','permovēre','fervēre')]
        out[f]=row
    for f,a,b in [('f37r',45,53),('f16r',46,52)]:
        out[f]['span_sha']=[sha(w.replace('@','o')) for w in d[f]['c'][a:b]]
    return out
if __name__=='__main__':print(json.dumps(sample(json.load(sys.stdin)),indent=2,ensure_ascii=False))

