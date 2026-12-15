"""Fixed lexical transfer from f115r.36; no tuning by solar panel."""
from pathlib import Path
import sys,re,hashlib,collections,json
HERE=Path(__file__).resolve().parent
A=HERE.parent/'round8-solar-object'
B=HERE.parent/'round12-hindi-bridge'
C=HERE.parent/'round12-hindi-second'
def check(f,hs):
    assert hashlib.sha256(f.read_bytes()).hexdigest()==hs,f
check(HERE/'PLAN.md','1e3cce0c20f62981b7b153df75bf8966370fb6fc0b354e4f4b9c2f19c9826610')
check(A/'result.json','d4ee1aa3b310d247c8f9b0fd65c71cf1a75abd9097bf7099e9b2b55b19f27def')
check(A/'verify.py','e77e91665ddd18842e0718838344dbf4035fd881f5c29daacd8e45c4c51b99eb')
check(C/'results.json','da01c5fa9c77933ba4654858d9d9772d0d8cd6ce5da1c39b626a753be389d00a')
check(C/'source-loci.json','12895d7ad52c67020cc829cec77536e33d5b70909a250777f4a635968200252a')
sys.path[:0]=[str(A),str(B)]
import verify as V
from revision import shift,nums
from project import render
from native import FILES
def code(w):
    z=render(w)
    if '?' in z:return '?'
    return nums(shift(bytes(map(int,z))))
def get_corpus(src):
    for line in src.splitlines():
        m=re.match(r'<(\w+\.\w+),([^>]+)>\s*(.*)$',line)
        if not m:continue
        key,role,e=m.groups()
        e=e.replace('<->','.')
        e=re.sub(r'(?<=[a-z])<![^>]*>(?=[a-z])','~',e)
        e=re.sub(r'<[%$]>|<![^>]*>', '',e)
        fields,excluded=V.tokens(e)
        for i,w in enumerate(fields):
            yield key,role,w
def one(text,prior,cand,target):
    D=V.locus(text)
    assert json.loads(json.dumps(V.compare(D,False)))==prior
    def field(w):return {'word':w,'shifted':code(w),'literal':w==cand,'rank':code(w)==target}
    def section(slots):
        a=[{'id':s,'entries':[field(w) for w in V.tokens(D[s])[0]],'exclude':V.tokens(D[s])[1]} for s in slots]
        z=[w for s in a for w in s['entries']]
        return {'locations':len(a),'words':len(z),'clear_ranks':sum(w['shifted']!='?' for w in z),
                'excluded':sum(s['exclude'] for s in a),'exact_literal':sum(w['literal'] for w in z),
                'exact_ranks':sum(w['rank'] for w in z),'evidence':a}
    sample={name:section(slots) for name,slots in [('rays_face',V.TOP),('rays_annulus',[V.LOWER]),('crescent',[V.MOON]),('stars',V.STARS)]}
    bg=[]
    for loc,role,w in get_corpus(text):
        bg.append((loc,role,w,code(w)))
    source=next(w for loc,role,w,c in bg if loc=='f115r.36' and w==cand)
    def tally(k=None):
        s=[(loc,role,w,u) for loc,role,w,u in bg if k is None or role[1]==k]
        return {'n':len(s),'exact_eva':sum(w==cand for _,_,w,u in s),'decodable_by_bridge':sum(u!='?' for _,_,w,u in s),
                'exact_rank':sum(u==target for _,_,w,u in s),'spelling_counts_for_rank':dict(sorted(collections.Counter(w for _,_,w,u in s if u==target).items()))}
    out={'source':field(source),'roles':sample,'context':{'all':tally(),'paragraph':tally('P'),'label':tally('L')},
         'rank_loci':[[loc,kind,w] for loc,kind,w,u in bg if u==target]}
    assert out['source']['literal'] and out['source']['rank']
    return out
def run(root):
    r0=json.loads((A/'result.json').read_text());r1=json.loads((C/'results.json').read_text())
    source=json.loads((C/'source-loci.json').read_text())
    cand=source['corpus']['ZL3b-n.txt']['f115r.36.word3']
    target=next(r['target'] for r in r1['rows'] if r['id']=='24.15')
    assert cand=='qoek' and target=='2.5.1.13'
    out={'control':r0['external_source_passes'],'Q14':r0['independent_quire_observation'],'editions':{}}
    for name in ('ZL3b-n.txt','IT2a-n.txt'):
        p=root/name;check(p,FILES[name]);s=p.read_text(encoding='utf-8-sig')
        out['editions'][name]=one(s,r0['editions'][name[:2]]['certain_space_only'],cand,target)
    return out
if __name__=='__main__':print(json.dumps(run(Path(sys.argv[1])),ensure_ascii=False,indent=1))
