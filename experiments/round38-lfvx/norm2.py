from collections import Counter,defaultdict
from pathlib import Path
from functools import lru_cache
from itertools import product
from hashlib import sha256
import os,re,json
S=json.loads(Path('settings.json').read_text())
assert sha256(Path('settings.json').read_bytes()).hexdigest() in Path('LOCK').read_text()
root=Path(os.environ.get('VM_ROOT','..')); alt=Path(os.environ.get('VM_LATIN','/tmp/voy_cipher'))
editions={'ZL':root/'ZL3b-n.txt','IT':root/'calendar/IT2a-n.txt','VT':alt/'VT0e-n.txt','RF':root/'calendar/RF1b-er.txt'}
def hc(s):return sha256(s.encode()).hexdigest()
def verified(fn):
    b=fn.read_bytes()
    assert sha256(b).hexdigest() in Path('LOCK').read_text()
    return b.decode('latin1')
@lru_cache(None)
def raw(ed):
    lines=verified(editions[ed]); out={};flags={}
    for l in lines.splitlines():
        m=re.match(r'^<(f(?:[0-9]+[rv][0-9]*|Ros))>.*?\$I=([A-Z])',l)
        if m:flags[m[1]]=m[2]
        m=re.match(r'^<(f(?:[0-9]+[rv][0-9]*|Ros)\.\d+),[^>]*>[ \t]*(.*)',l)
        if m:
            k=m[1]
            assert k not in out,k
            out[k]=m[2]
    return out,flags
# j=join, b=boundary. 5 knobs in order figure, comma, alternative,
# braces and apostrophes, other markers. ASCII lowercase letters only.
grid=[''.join(x)for x in product('bj','bj','fodl','jb','jb')]
def words(s,code):
    f,c,a,r,x=code
    sep={'b':' ','j':''}
    t=re.sub('<[^>]*>','',s.replace('<->',sep[f]))
    def rep(m):
        u=m[1]
        if a=='f':return u.split(':')[0]
        if a=='l':return u.split(':')[-1]
        if a=='d':return ' '+u.replace(':',' ')+' '
        assert a=='o'
        return ''
    t=re.sub(r'\[([^][]*)\]',rep,t)
    t=t.replace(', ',sep[c]+' ').replace(',',sep[c]).replace('.',' ')
    t=re.sub(r"[{}']",sep[r],t)
    return tuple(re.sub('[^a-z\\s]',sep[x],t).split())
def parse(ed,code):
    data,_=raw(ed)
    return {k:words(s,code)for k,s in data.items()}
def score(t):
    w=[w for line in t.values()for w in line]
    q=[sum(bool(line)for line in t.values()),len(w),len(set(w)),len({k.split('.')[0]for k,line in t.items()if line})]
    r=[a-b for a,b in zip(q,S['fit'])]
    return {'metadata':q,'fit':[sum(v==0 for v in r),-sum(abs(v)for v in r)],'digest':hc(''.join(k+' '+' '.join(z)+'\n'for k,z in t.items()))}
def rank():
    v={code:score(parse('ZL',code))for code in grid}
    best=max(z['fit']for z in v.values())
    winners=[k for k,z in v.items()if z['fit']==best]
    unique={};out=[]
    for k in winners:
        if v[k]['digest']not in unique:unique[v[k]['digest']]=k;out.append(k)
    return {'target':S['fit'],'editions':{ed:[len(raw(ed)[0]),len(raw(ed)[1])]for ed in editions},
             'candidates':v,'all_winners':winners,'distinct_winner_representatives':out}
if __name__=='__main__':print(json.dumps(rank(),indent=2))

