"""Independent necessary-condition test. Read ZIP data and Python literal constants; do not run repository code."""
import ast,re,zipfile,json,hashlib,os
from collections import Counter,defaultdict
from functools import lru_cache
from pathlib import Path
import itertools
root=Path(os.environ["VOY_MARG_DATA"])
sha="59472f00905ad923258bf529ea1420b35694ffa3"
archive=zipfile.ZipFile(root/'m43repo.zip')
def read(n):
 return archive.read('voynich-'+sha+'/'+n).decode('utf-8','replace')
def get_json(n):return json.loads(read('data/json/'+n+'.json'))
config=ast.parse(read('src/voynich/core/config.py'))
def constant(name):
 vals=[ast.literal_eval(s.value) for s in config.body if isinstance(s,ast.Assign) and getattr(s.targets[0],'id','')==name]
 assert len(vals)==1
 return vals[0]
prefix=constant('SIGLA_PREFIX_MAP');suffix=constant('SIGLA_SUFFIX_MAP')
assert constant('FOLIO_LIMIT_DEMO')==10
assert constant('BEAM_WIDTH_TRIGRAM')==15
def latin_list():
 return [a for src in ['circa_instans','macer_floridus'] for entry in get_json(src)[src.upper()+'_ENTRIES'] for a in entry.split()]
guaranteed=Counter(latin_list())
@lru_cache(None)
def classes(word):
 w=word.lower()
 if len(w)<2:return frozenset()
 p={k for k,values in prefix.items() if w.startswith(tuple(values))} or {''}
 s={k for k,values in suffix.items() if w.endswith(tuple(values))} or {''}
 return frozenset(itertools.product(p,s))
bucket=defaultdict(set)
for w in guaranteed:
 for c in classes(w):bucket[c].add(w)
def strip_tags(s):
 s=re.sub(r'<![^>]*>','',s)
 s=re.sub(r'<[-~]>',' ',s).replace('<$>','').rstrip('-=')
 s=re.sub(r'\[([^:\]]*?):[^\]]*?\]',r'\1',s)
 s=re.sub(r'@\d+;?','',s.lower().replace('.',' ').replace('*','').replace('?','').replace(',','').replace("'",''))
 return re.sub(r'[^a-z ]','',re.sub(r'\s+',' ',s)).split()
def ivtff(source='ZL3b-n.txt',strict=False):
 pages={};lang={};locs={};physical=Counter()
 for s in read('data/corpus/'+source).splitlines():
  if s.startswith('#') or not s.strip():continue
  m=re.match(r'^<(f\d+[rv]\d?)>\s*(.*)',s)
  if m or s.strip().startswith('<!'):
   if m:
    page=m[1];pages[page]=[];locs[page]=[];lang[page]=''
   l=re.search(r'\$L=([AB])',s)
   if l:lang[page]=l[1]
   continue
  m=re.match(r'^<([^>]+)>\s*(.*)',s)
  if not m:continue
  tag=m[1]
  group=re.search(r'\.([PLCRTX])\d',tag) or re.search(r'\.([A-Z])',tag)
  kind=group[1] if group else 'P'
  true=tag.split(',')[1][1] if ',' in tag else '?'
  if (true if strict else kind)!='P':continue
  w=strip_tags(m[2])
  if lang[page]=='A':physical[true]+=len(w)
  pages[page].extend(w)
  locs[page].extend([tag.partition(',')[0]+':'+str(i+1) for i in range(len(w))])
 p={k:items for k,items in pages.items() if items and lang[k]=='A'}
 return p,[w for words in p.values() for w in words],locs,physical
def sample():
 data=get_json('voynich_corpus')
 p={f:' '.join(v['text']).split() for f,v in data['SAMPLE_CORPUS'].items() if v['lang']=='A'}
 seq=[w for n,k in data['SECTIONS'].items() if k.get('currier_lang')=='A' for v in data['SAMPLE_CORPUS'].values() if v['section']==n for s in v['text'] for w in s.split()]
 return p,seq,{f:[f+':sample:'+str(i+1) for i in range(len(row))] for f,row in p.items()},{}
def valid(seq):
 types=sorted(w for w,n in Counter(seq).items() if n>=2)
 size=len(types);alpha=len(set(''.join(types)))
 def aff(is_prefix):
  counts=Counter(w[:k] if is_prefix else w[-k:] for w in types for k in range(1,min(5,len(w))))
  return [x for x,n in counts.most_common() if n>=10 and n/max(.01,size/max(1,alpha**len(x)))>2][:30]
 return aff(True),aff(False),size,alpha
def parts(w,pre,suf):
 p=next((w[:i] for i in range(min(5,len(w)-1),0,-1) if w[:i] in pre),'')
 r=w[len(p):]
 s=next((r[-i:] for i in range(min(5,len(r)-1),0,-1) if r[-i:] in suf),'')
 return p,s
@lru_cache(None)
def gate(pair):
 p,s=pair
 open_branches=[]
 for region in [(p,s),(p,''),('',s)]:
  open_branches.append(region)
  if bucket.get(region):
   return frozenset(open_branches),region
 return frozenset(open_branches),None
@lru_cache(None)
def possible(pair,word):
 allowed,forced=gate(pair)
 return forced is None or bool(classes(word)&allowed)
def scan(pairs,phrase):
 scores=[sum(not possible(x,w) for x,w in zip(pairs[i:],phrase)) for i in range(1+len(pairs)-len(phrase))]
 if not scores:return dict(windows=0)
 return dict(windows=len(scores),possible=scores.count(0),minimum=min(scores),first_min=1+scores.index(min(scores)),first=scores[0])
def default_excerpt():
 first=read('README.md').split('### Phase 10:',1)[1].split('\n> ',1)[1].split('...',1)[0]
 return first.lower().split()
def run(s):
 page,seq,addresses,flags=s
 pfx,sfx,size,alpha=valid(seq)
 source=page['f1r'];quote=default_excerpt()
 tag={w:parts(w,pfx,sfx) for ws in page.values() for w in ws}
 for pair in set(tag.values()):
  allowed,forced=gate(pair)
  if forced is None:continue
  assert all(possible(pair,w) for w in bucket[forced])
 feature_groups=defaultdict(list)
 for w,t in sorted(tag.items()):feature_groups[(len(w),t)].append(w)
 alternatives={w:ws[(i+1)%len(ws)] for ws in feature_groups.values() for i,w in enumerate(ws)}
 assert all(tag[x]==tag[y] and len(x)==len(y) for x,y in alternatives.items())
 assert set(alternatives.values())==set(tag)
 starts={}
 for f,ws in list(page.items())[:10]:
  if len(ws)<5:continue
  scores=scan([tag[x] for x in ws],quote)
  starts[f]=dict(N=len(ws),change=sum(w!=alternatives[w] for w in ws),**scores)
 bad=[];demo=[]
 for i,(x,y) in enumerate(zip(source,quote)):
  t=tag[x];allowed,forced=gate(t)
  ok=possible(t,y)
  if not ok:bad.append(i+1)
  demo.append([i+1,addresses['f1r'][i],x,t,forced,len(bucket.get(forced,[])),ok,alternatives[x]])
 return dict(training_size=len(seq),repeat_types=size,alphabet=alpha,valid_p=pfx,valid_s=sfx,loci=flags,start=starts,
   f1r_rejected=bad,f1r_sample=demo,n_merged=len(set(tag.values())),n_types=len(tag))
if __name__=="__main__":
 q=default_excerpt()
 main=dict(f1r_quote_len=len(q),excerpt_sha256=hashlib.sha256(' '.join(q).encode()).hexdigest(),latin_guaranteed=len(latin_list()),latin_types=len(guaranteed),occupied=len(bucket))
 main.update(ZL=run(ivtff()),SAMPLE=run(sample()),ZL_correctP=run(ivtff(strict=True)),IT=run(ivtff('IT2a-n.txt')),RF=run(ivtff('RF1b-e.txt')))
 print(json.dumps(main,indent=2,sort_keys=True))
