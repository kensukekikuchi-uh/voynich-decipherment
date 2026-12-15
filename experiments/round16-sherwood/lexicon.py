"""Audit only the selected public words; no full dictionary text or facsimile is bundled."""
from ava import *
import unicodedata
def clean(s):
 return ''.join(c for c in unicodedata.normalize('NFD',s.casefold()) if not unicodedata.combining(c))
def lexicon():
 f=D/'m16fltor.txt'
 assert sha(f)=='68ea7c5636a97216b9747c473a649f951c8344cb6df0bf09e4102946d5380847'
 lookup=defaultdict(list); herbs=defaultdict(set);single=defaultdict(set)
 for i,row in enumerate(f.read_text(encoding='utf8').split('\n\n'),1):
  if ',' not in row:continue
  head,gloss=row.strip().split(',',1)
  k=clean(head.strip())
  if not re.fullmatch('[a-z]+',k):continue
  lookup[k].append((i,clean(gloss.strip())))
  single[bag(k)].add(k)
  if re.search(r'\b(?:hearb|herb|plant)(?:e|es|s)?\b',clean(gloss)):herbs[bag(k)].add(k)
 return single,herbs,lookup
def one():
 single,herbs,lookup=lexicon()
 inf={'keys':len(lookup),'gloss_hit_keys':sum(map(len,herbs.values()))}
 for pattern in ['pimp(?:e|i)rnell?','lung[- ]?wort','ling[- ]?wort']:
  inf[pattern]=sorted(k for k,vs in lookup.items() if any(re.search(pattern,g) for _,g in vs))
 ex=load('examples.json')
 inf['stated']={}
 for p,d in ex.items():
  k=d['target'].split()[-1];a=bag(k)
  inf['stated'][p]={'head':k,'exact':k in lookup,'anagrams':sorted(single.get(a,[])),'heuristic_botanical':sorted(herbs.get(a,[]))}
 rows=corpus('ZL')
 inf['zel']={}
 for p in ex:
  counts=Counter();pool=set();scarce=set();bags=set()
  for loc,seq in windows(rows[p]):
   for v in ava(seq,'strict'):
    if not 4<=len(v)<=11:continue
    b=bag(v);counts['mapped']+=1;bags.add(b)
    if b in single:
     counts['dictionary']+=1;pool|=single[b]
    if b in herbs:
     counts['herbal']+=1;scarce|=herbs[b]
  inf['zel'][p]={'windows':dict(counts),'different_bags':len(bags),'different_headwords':len(pool),'herbal_proxy':len(scarce)}
 print('Lookup',inf['keys'],inf['gloss_hit_keys'],inf['lung[- ]?wort'])
 print('Stated',inf['stated'])
 print('ZL',inf['zel'])
 (H/'lexicon.json').write_text(json.dumps(inf,indent=1,ensure_ascii=False)+'\n')
if __name__=='__main__':one()
