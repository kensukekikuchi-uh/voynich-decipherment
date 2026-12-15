"""Test necessary word-shape conditions only, not the contextual decoder."""
from pathlib import Path
import sys,csv,io,collections
sys.path.insert(0,str(Path('..')/'round43-ruckman'))
from features import *
assert hashlib.sha256((root/'m43repo.zip').read_bytes()).hexdigest()=='19f8fd1c04f36cc2b2ded74665238c51c3b61f31d9574254502d39823c445870'
def static(name):
 src=ast.parse(read("src/voynich/modules/"+name+".py"))
 return {u.targets[0].id:ast.literal_eval(u.value) for u in src.body if type(u)==ast.Assign and type(u.targets[0])==ast.Name}
ph=static("phase11/phonetic_skeletonizer")
Lc=ph['LATIN_CONSONANT_CLASSES'];Vc=ph['VOYNICH_CONSONANT_CLASSES']
fz=static("phase12/fuzzy_skeletonizer")
vowels=fz['VOYNICH_VOWELS'];sem=fz['SEMI_CONSONANT_MAP']
targets={'f90r1':'achillea','f96v':'ruta'}
meta=get_json("botanical_identifications")["PLANT_IDS"]
def table():
 names={}
 for r in csv.DictReader(io.StringIO(read("data/Voynich_Botanicals.csv"))):
  names[r['Scientific Name'].strip()]=[n.strip().split('(')[0].strip().lower() for n in r['Medieval Latin Names'].split(',') if n.strip()]
 out={page:list(dict.fromkeys(w for c in entry['candidates'] for w in names.get(c,[]))) for page,entry in meta.items()}
 return out
byname=table()
def join(letters):return '-'.join(k for k,_ in itertools.groupby(letters))
def latin(word):return join(Lc[x] for x in word.lower() if x in Lc)
@lru_cache(None)
def native(w):
 opts=[];i=0
 while i<len(w):
  x=w[i]
  if i+1<len(w) and w[i:i+2] in Vc:opts.append([(Vc[w[i:i+2]],1.)]);i+=2;continue
  if x in Vc:opts.append([(Vc[x],1.)])
  elif x in sem and (i==0 or (i+1<len(w) and w[i-1] in vowels and w[i+1] in vowels)):opts.append([('',.7),(sem[x],.3)])
  i+=1
 ret={}
 for path in itertools.product(*opts):
  sig=join(x for x,_ in path if x)
  s=1.
  for _,q in path:s*=q
  if sig:ret[sig]=max(ret.get(sig,0.),s)
 return ret
def decompose(word,prefixes,suffixes):
 p,s=parts(word,prefixes,suffixes)
 stem=word[len(p):len(word)-len(s)]
 assert stem and p+stem+s==word
 return p,stem,s
def diction():
 terms=Counter(corpus()[0]);sets=defaultdict(list)
 for word,n in sorted(terms.items(),key=lambda r:(-r[1],r[0])):
  sk=latin(word)
  if sk:sets[sk].append(word)
 return terms,sets
freq,vocab=diction()
branched={f:{w:latin(w) for w in byname[f]} for f in targets}
def record(source='ZL3b-n.txt'):
 pages,seq,loc,_=ivtff(source);p,s,*_=valid(seq)
 labels={k:v for k,v in byname.items() if v and len(pages.get(k,[]))>=5}
 hands={t.group(1):t.group(2) for t in re.finditer(r'^<(f\d+[rv]\d?)>.*?\$H=([^\s>]+)',read('data/corpus/'+source),re.M)}
 ret={}
 for f,expect in targets.items():
  wanted=latin(expect)
  assert len(wanted.split('-'))==2
  hits={};rows=[];comps=[]
  for page in pages:
   if page not in labels or len(pages[page])<5:continue
   z=Counter()
   for i,w in enumerate(pages[page]):
    pf,stem,sf=decompose(w,p,s)
    fromstem=native(stem);fromwhole=native(w)
    for key,ok in [('stem',wanted in fromstem),('full',wanted in fromwhole),('either',wanted in fromstem or wanted in fromwhole)]:
     if ok:z[key]+=1
    if page!=f:continue
    if wanted in fromstem or wanted in fromwhole:rows.append(dict(position=loc[page][i],number=i+1,native=w,parts=(pf,stem,sf),from_stem=fromstem,from_full=fromwhole))
    for alt,sig in branched[f].items():
     if alt!=expect and (sig in fromstem or sig in fromwhole):comps.append(dict(alternative=alt,position=loc[page][i],number=i+1,word=w))
   hits[page]=dict(scribe=hands.get(page,'?'),n=len(pages[page]),**{k:z[k]for k in ('stem','full','either')})
  assert f in hits
  def panel(which):
   sub=[r for k,r in hits.items() if k!=f and (which=='all' or r['scribe']==hits[f]['scribe'])]
   tar=hits[f]
   return dict(pages=len(sub),n=sum(r['n'] for r in sub),pages_with_slot=sum(r['either']>0 for r in sub),hits=sum(r['either'] for r in sub),fraction_at_least=sum(r['either']*tar['n']>=tar['either']*r['n']for r in sub))
  ret[f]=dict(name=expect,tag=wanted,alternatives=branched[f],other_hits=comps,targets=rows,source=meta[f]['source'],training_forms={k:freq[k] for k in branched[f]},competitor_types=len(vocab[wanted]),competitors={k:freq[k] for k in vocab[wanted]},own=hits[f],panel=hits,other_all=panel('all'),other_same=panel('hand'))
 return dict(testable_decoded=len(labels),metadata=len(byname),pages_in_class=len(pages),vocab=len(freq),result=ret)
if __name__=='__main__':print(json.dumps({k[:2]:record(k) for k in ('ZL3b-n.txt','IT2a-n.txt','RF1b-e.txt')},indent=2,sort_keys=True))
