from norm2 import *
from checks38 import M,required,banned,score38,necessary,getgoal
from compare38 import lexical
import groups38
def keep(s):
    t=re.sub('<[^>]*>','',s.replace('<->',' '))
    t=re.sub(r'\[([^][]*)\]',lambda m:m[1].split(':')[0],t)
    t=t.replace(',',' ').replace('.',' ')
    t=re.sub(r"[{}']", '',t)
    def repl(m):
        i=int(m[1]);assert 128<=i<=255
        return chr(0xe000+i)
    token=re.sub(r'@(\d{3});',repl,t)
    token=re.sub(r'[^a-z?\s\ue080-\ue0ff]','',token)
    return tuple(re.sub('[\ue080-\ue0ff]',lambda x:'@'+str(ord(x[0])-0xe000)+';',w)for w in token.split())
def dispatch(ed,code):
    assert ed=='ZL' and code=='IVraw'
    return {k:keep(s)for k,s in raw(ed)[0].items()}
def audit():
    rows=dispatch('ZL','IVraw');d=defaultdict(list)
    for k,t in rows.items():
        assert all(re.fullmatch(r'(?:[a-z?]|@\d{3};)+',w)for w in t)
        for j,w in enumerate(t):
            if w.startswith('qok'):d[w].append((k,t,j,w))
    q=sum(d.values(),[])
    g={w:score38(v,{w})for w,v in d.items()}
    res=dict(meta=score(rows),lexical=lexical(rows),
             special_qok={w:len(v)for w,v in sorted(d.items())if '?'in w or '@'in w},
             focus={k:rows[k]for k in ('f78v.10','f83v.17')})
    for m,pool in [('primary',set(d)-banned),('overlap',set(d))]:
        b=necessary(q,pool,g,getgoal())
        if not b['fail']:
            b['exact']=groups38.solve('IVraw',m,parser=dispatch)
        res[m]=b
    return res
if __name__=='__main__':print(json.dumps(audit(),indent=1))

