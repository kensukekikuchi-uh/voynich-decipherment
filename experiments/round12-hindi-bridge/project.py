"""2024 author's Table 2, rendered into fixed conventional EVA. See PLAN.md."""
from pathlib import Path
import json,csv,sys,re,hashlib
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'round11-abjad-transfer'))
from native import load
T={'ckh':11,'cth':16,'cfh':17,'cph':18,'iin':22,'in':21,'sh':4,'ch':3,'qo':(7,5),
   'o':5,'a':2,'s':2,'e':1,'i':1,'y':6,'r':11,'l':25,'d':10,'k':8,'t':13,'m':26,
   'g':20,'n':20,'f':14,'p':15}
def render(src):
    items=[]
    while src:
        key=next((c for c in T if src.startswith(c)),None)
        if key is None:items.append('?');src=src[1:];continue
        r=T[key];items.extend(map(str,r if type(r)==tuple else [r]));src=src[len(key):]
    return items
def projection(text):
    raw=[text['f1r.'+str(i)] for i in range(1,7)]
    rowfields=[re.split('[.,]',re.sub(r'\[([^\]:]+):[^\]]*\]',r'\1',r)) for r in raw]
    return [{'locus':f'f1r.{i}','source':w,'fields':['.'.join(render(t)) for t in fs], 'ranks':'.'.join(x for t in fs for x in render(t))} for i,(w,fs) in enumerate(zip(raw,rowfields),1)]
def project(root,fetch=False):
    return {n:projection(load(root,n,fetch)) for n in ['ZL3b-n.txt','IT2a-n.txt']}
if __name__=='__main__':print(json.dumps(project(Path(sys.argv[1]),'--fetch' in sys.argv),indent=1))
