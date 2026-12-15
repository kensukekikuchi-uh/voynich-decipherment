"""Historical graphic control after reading the PPEA F introduction.
Adjacent, explicitly marked line-leading paraphs on one face; use edition color tags directly.
This is not a test of whether the manuscripts were related or their words were encoded alike.
"""
from score import *
def measure(D,name):
    f='PPEA-'+name+'-text.xml';root=ET.parse(check(D/f,CORPORA[f][1]))
    def render(e):
        if e.tag in ('note','del','corr','reg','ref','supplied','rdg'):return ''
        if e.tag=='space':return ' '
        return (e.text or '')+''.join(render(x)+(x.tail or '')for x in e)
    marks=set()
    for ln in root.iter('l'):
        s=render(ln).lstrip()
        if not s.startswith('¶')or not re.search('[a-zþȝð]+|&',s[1:].lower()):continue
        mark=next((h for h in ln.iter('hi')if (h.text or '').strip()=='¶'),None)
        if mark is not None:marks.add(mark)
    pg=None;seq=defaultdict(list)
    for x in root.iter():
        if x.tag=='milestone'and x.get('unit')=='fol.':pg=x.get('n')
        if x in marks and pg:
            seq[pg].append(x.get('rend','?'))
    T={}
    for k,r in seq.items():
        labels=['rb','bl','gr']
        known=[x for x in r if x in labels]
        pairs=[(a,b)for a,b in zip(r,r[1:])if a in labels and b in labels]
        n=len(known);q=sum(x=='rb'for x in known)
        T[k]=dict(tags=r,eligible=n,adjacent=len(pairs),alternating=sum((a=='rb')!=(b=='rb')for a,b in pairs),
                  within_face_shuffle=len(pairs)*2*q*(n-q)/(n*(n-1))if n>=2 else 0)
    return {'counts':dict(Counter(x for r in seq.values()for x in r)),'per_face':T}|{k:sum(x[k]for x in T.values()) for k in ['eligible','adjacent','alternating','within_face_shuffle']}
if __name__=='__main__':
    out={k:measure(Path(sys.argv[1]),k)for k in ['F','L']}
    for k,r in out.items():print(k,{key:v for key,v in r.items() if key!='per_face'})
    write(HOME/'colours.json',out)
