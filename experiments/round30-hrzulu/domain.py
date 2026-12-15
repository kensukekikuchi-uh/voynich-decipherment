"""A certificate for the published function on all nonempty lowercase ASCII words.
Only literal Python constants are read; never import or run the third-party code.
"""
import ast,re,os,itertools,sys,hashlib,json
from pathlib import Path
from collections import Counter,defaultdict
R=Path(os.environ.get('VM_ROOT',Path(__file__).resolve().parent.parent))
D=Path(os.environ.get('VM_HR',R/'hr'))
def get(p,h):
 b=p.read_bytes()
 assert hashlib.sha256(b).hexdigest()==h,p
 return b
def extract(text):
 tree=ast.parse(text);d={}
 for n in ast.walk(tree):
  if isinstance(n,ast.ClassDef)and n.name=='VoynichDecoder':d['class_hash']=hashlib.sha256(ast.dump(n).encode()).hexdigest()
  if isinstance(n,ast.Assign) and len(n.targets)==1:
   x=n.targets[0]
   if isinstance(x,ast.Attribute) and x.attr in ['gallows','lexicon','exceptions','null_prefixes','null_suffixes']:d[x.attr]=ast.literal_eval(n.value)
   if isinstance(x,ast.Name)and x.id=='test_cases':d[x.id]=ast.literal_eval(n.value)
 loops=[n for n in ast.walk(tree)if isinstance(n,ast.For)and isinstance(n.iter,ast.Name)and n.iter.id=='test_cases']
 assert len(loops)==1 and not any(isinstance(v,(ast.Assert,ast.If,ast.Raise,ast.Break,ast.Compare))for v in ast.walk(loops[0]))
 assert '10/10' in text and not any(isinstance(z,ast.Assert)for z in ast.walk(tree))
 return d
S=extract(get(D/'0-voynich_decoder.py','f32a43bf23c0645cfc1bc20777689f9493bd65d626e114be1830ae26fc903b31').decode())
assert S==extract(get(D/'1-voynich_decoder.py','b3c397b3c2a4412bc28f0a486416c09f29d8bdcb5be0d4ea90a1440ec745a804').decode())
guide=get(D/'0-README.md','5bb50338d66a7e646baca29c7f92809f5acfd56ab6d336b414e8121786f585de')
assert guide==(D/'1-README.md').read_bytes()
example=re.search('texto_eva = "([^"]+)"',guide.decode())[1].split()
claims=re.search('Salida esperada: (.+)',guide.decode())[1].strip().split(' | ')
samples=[('f'+re.search(r'Folio (\d+[rv])',s)[1],v.split())for s,v in S['test_cases']]
assert len(samples)==10 and samples[5]==('f75v',example) and len(claims)==len(example)==7
G,L,E=S['gallows'],S['lexicon'],S['exceptions']
assert len(L)==25 and len(E)==4 and ''.join(G)=='kftp'
assert S['null_prefixes']==r'^(qo|ch|sh|y)' and S['null_suffixes']==r'(dy|ey|y)$'
gall=set(G)
assert all(re.fullmatch('[a-z]+',v)for v in list(L)+list(E))
assert all(not re.fullmatch('[a-z]*',v)for v in list(L.values())+list(E.values()))
def render(r,M):
 label=L.get(r,'<'+r+'>')
 return ' + '.join(G[g]for g in M)+' ('+label+')'if M else label
def structure(w):
 assert re.fullmatch('[a-z]+',w)
 if w in E:return E[w],'','exception'
 M=''.join(g for g in G if g in w)
 x=''.join(c for c in w if c not in gall)
 for h in ('qo','ch','sh','y'):
  if x.startswith(h):x=x[len(h):];break
 for t in ('dy','ey','y'):
  if x.endswith(t):x=x[:-len(t)];break
 return (x,M,'main')if x else(w.replace('y',''),M,'fallback')
def reference(w):
 # Separately written regex realization, compared against prefix/suffix implementation.
 if w in E:return E[w],'','exception'
 M=''.join(dict.fromkeys(g for g in G.keys()if g in w))
 stripped=re.sub('[kftp]','',w)
 stripped=re.sub(S['null_suffixes'],'',re.sub(S['null_prefixes'],'',stripped))
 return (stripped,M,'main')if stripped else(re.sub('y','',w),M,'fallback')
def decode(w):
 r,M,path=structure(w);assert reference(w)==(r,M,path)
 return dict(input=w,root=r,gallows=M,via=path,listed_root=r in L,word_out=render(r,M))
def insertions(r):
 if 'y'in r:return
 yield r
 for a in range(len(r)+1):
  yield r[:a]+'y'+r[a:]
  for b in range(a,len(r)+1):yield r[:a]+'y'+r[a:b]+'y'+r[b:]
def power(G):
 return [''.join(x)for n in range(len(G)+1)for x in itertools.combinations(G,n)]
def attainable(r):
 cert={}
 # For any gallow-free nonempty spelling, a witness exists for each of 16 gallow sets.
 if not gall.intersection(r):
  for M in power(G):
   w=M+'qo'+r+'ey'
   assert structure(w)==(r,M,'main')==reference(w)
   cert[M]=w
 # For every nonempty r, fallback adds only these possible input words.
 F=[w for w in insertions(r)if reference(w)==structure(w)and structure(w)[0]==r and structure(w)[2]=='fallback']
 for w in F:cert.setdefault(structure(w)[1],w)
 return dict(witness=cert,fallback=F,gallow_elided=''.join(c for c in r if c not in gall))
def normalize(s):
 # For the stated comparison, ignore only punctuation around/across components, never word content or case.
 return re.sub(r'[ \t\[\]\(\)<>+]','',s)
def ranges():
 certs={r:attainable(r)for r in L}
 result={}
 for r,d in certs.items():
  for M,w in d['witness'].items():
   label=render(r,M)
   result.setdefault(label,w)
 for w in E:result.setdefault(decode(w)['word_out'],w)
 # Other outputs only contain bracketed ASCII LOWER strings. Check that these cannot match our candidate
 # core fields even after punctuation removal; gallows labels contain / and [ ] and may not be dropped.
 for m in power(G):
  p=normalize(''.join(G[x]for x in m))
  for answer in map(normalize,claims):
   if answer.startswith(p):assert not re.fullmatch('[a-z]*',answer[len(p):])
 slots=[]
 for w,y in zip(example,claims):
  z=decode(w)
  slots.append(dict(token=w,reported=y,actual=z,exact=y==z['word_out'],content=normalize(y)==normalize(z['word_out']),exists_exact=result.get(y),exists_content=next((v for k,v in result.items()if normalize(k)==normalize(y)),None)))
 return dict(root_proofs=certs,dead=[k for k,v in certs.items()if not v['witness']],reachable_senses=len({L[r]for r,d in certs.items()if d['witness']}),unique_senses=len(set(L.values())),direct_exceptions={w:decode(w)['word_out']for w in E},worked=slots)
def check():
 # Full fallback inverse on a reduced domain. Every witness y-insertion is checked against an
 # independently formed preimage: all occurrences of a single optional prefix followed by a
 # single optional suffix, woven through the prescribed gallows. Then exhaustive short words.
 n=0;F=defaultdict(set)
 alphabet='kftpyqochsdeax'
 for m in range(1,5):
  for W in itertools.product(alphabet,repeat=m):
   w=''.join(W);r,g,t=structure(w)
   assert reference(w)==(r,g,t)
   if t=='fallback':F[r].add(w)
   n+=1
 G0=defaultdict(set)
 for m in range(0,5):
  for W in itertools.product(G,repeat=m):
   for p,s in itertools.product(['','qo','ch','sh','y'],['','dy','ey','y']):
    chars=p+s;total=m+len(chars)
    if not 1<=total<=4:continue
    for inds in itertools.combinations(range(total),m):
     cw=iter(W);cz=iter(chars)
     w=''.join(next(cw)if j in inds else next(cz)for j in range(total))
     if w not in E:G0[w.replace('y','')].add(w)
 assert G0==F
 for r,words in F.items():
  assert {w for w in insertions(r)if w and len(w)<=4 and reference(w)[2]=='fallback'}==words
 assert structure('kqoey')==('kqoe','k','fallback')
 assert 'kqoey'in attainable('kqoe')['fallback']
 return dict(exhaustive_n=n,alphabet=alphabet,fallback_n=sum(map(len,F.values())),fallback_roots=len(F),worked_positive='kqoey')
def main():
 out=ranges()
 out.update(checks=check(),class_ast=S['class_hash'],tests_unchanged=True,examples=[dict(face=f,slots=[decode(w)for w in W])for f,W in samples])
 return out
if __name__=='__main__':print(json.dumps(main(),ensure_ascii=False,indent=2))

