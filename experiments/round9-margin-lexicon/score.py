"""Primary 4 named pairs from Cambridge Jesus College Q.D.1. No inferred linguistic mapping."""
from pathlib import Path
import itertools,json,hashlib,os,collections,xml.etree.ElementTree as E
H=Path(__file__).resolve().parent
D=Path(os.environ.get('VOY_MARG_DATA',H/'inputs')).resolve()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
assert sha(H/'PLAN.md')=='2c8cd58af7e33f644df75a27a49256e7de787117e5c7a5f35a03ed0f2bc545f2'
assert sha(H/'READERS.md')=='5371eb06b2abe355a9cdb1244dae280f6b95aa2f7c5982e2c159e6f4a5c5b238'
assert sha(H/'registered.json')=='23bb73d20564d9af531a154b3f5b099f294b4897b1cc848d57832ab8a1b73b38'
reg=json.loads((H/'registered.json').read_text())
for f,r in reg['inputs'].items():assert sha(D/f)==r['sha256']
M=json.loads((D/'mje-manifest.json').read_text())['sequences'][0]['canvases']
assert (M[318]['label'],M[278]['label'])==('159r','139r')
xml=E.parse(D/'mje-meta.xml')
def get(n,gloss,part):
 a=[el for el in xml.findall('.//{*}msItem') if el.find('{*}locus[@from="'+n+'"]') is not None and gloss in el.findtext('{*}title','')]
 assert len(a)==1
 return ' '.join(''.join(a[0].find('{*}'+part).itertext()).split()).lower()
assert get('159r','Latin-English synonym','incipit').endswith('anetum id est dylle')
assert get('139r','glosses of herbs','explicit').endswith('amaruste anglice maythe endyiue agrestis anglice sawthistill acedule anglice sorrell')
def norm(s):return ''.join(s.lower().replace('ſ','s').replace('j','i').replace('v','u').split())
L=['dill',None,'wild endive','sorrel']
R_aux=['anethum','mentha','sonchus','acetosa']
rawEN=['dylle','maythe','sawthistill','sorrell']
rawLA=['anetum','amaruste','endyiue agrestis','acedule']
modern_confirmed=['dill',None,None,'sorrel']
def permute(arr,ref):
 def hits(p):return [i+1 for i,j in enumerate(p) if arr[i] and ref[j] and norm(arr[i])==norm(ref[j])]
 h=hits(range(4))
 hist=collections.Counter(len(hits(p)) for p in itertools.permutations(range(4)))
 return dict(hits=h,numerator=len(h),denominator=4,shifts=[len(hits([(i+k)%4 for i in range(4)])) for k in range(4)],hist=hist,permutations=sum(hist.values()),at_least=sum(v for k,v in hist.items() if k>=len(h)))
result=dict(primary=L,witness=rawEN,reverse_exploratory=R_aux,latin=rawLA,modern_confirmed_only=modern_confirmed,spelling=permute(L,rawEN),sense=permute(L,modern_confirmed),reverse_spelling=permute(R_aux,rawLA))
assert result['sense']['hits']==[1,4] and result['sense']['at_least']==2 and not result['spelling']['hits'] and not result['reverse_spelling']['hits']
target=H/'result.json'
target.write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(sha(target));print(result)

