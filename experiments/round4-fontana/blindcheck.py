"""Blind noisy observation: compare to 15-word windows without changing the key."""
from source import D,pages
from collections import Counter
from pathlib import Path
import json, re, random, hashlib, subprocess, os,unicodedata as ud
key='abcdefghiklmnopqrstuxyz'
ids=Path('blind-ids.txt').read_text().strip().replace('~','').replace('|',' ').replace('\n',' ').replace('-','')
def reading(k):
 return re.sub(r'[0-9][0-9]',lambda m:k[int(m[0])-1],ids)
def makewin(pg):
 return [(k,i+1,q[i:i+15])for k,q in pg.items()for i in range(len(q)-14)]
def normalize(s):
 return re.sub('[^a-z]','',ud.normalize('NFKD',s.lower()).encode('ascii','ignore').decode()).replace('v','u').replace('j','i')
def median(x):return sorted(x)[len(x)//2]
pg=pages()
expected_hash=(Path('printed_sha256.txt').read_text().strip() if Path('printed_sha256.txt').is_file() else None)
if expected_hash:assert hashlib.sha256((json.dumps(pg,indent=2)+'\n').encode()).hexdigest()==expected_hash
windows=makewin(pg);N=len(windows)
index=next(i for i,(k,n,w) in enumerate(windows)if k=='86v' and n==1)
for name in ('phil','vienna'):
 raw=json.loads((D/(name+'-lines.json')).read_text())
 group={k:list(filter(None,map(normalize,' '.join(lines).split()))) for k,lines in raw.items()}
 windows.extend(makewin(group))
rng=random.Random(63586);keys=[key]+[''.join(rng.sample(key,len(key)))for _ in range(9999)]
subprocess.run(['g++','-O3','-std=c++17','distance.cpp','-o',str(D/'font-cost')],check=True)
res={'version':'exploratory noisy retrieval','key_sha256':hashlib.sha256(key.encode()).hexdigest(),'identified_symbols':len(re.findall(r'\d\d',ids)),'wildcard_one':ids.count('?'),'wildcard_many':ids.count('*'),'known_types':len(set(re.findall(r'\d\d',ids))),'omont_word_counts':{k:len(v)for k,v in pg.items()},'omont_15_windows':N,'target':{'folio':'86v','start1':1},'results':{}}
for separator in ['',' ']:
 lines=[' '.join(map(str,[len(windows),N,index,len(keys)]))]+[separator.join(q[2]) for q in windows]+[separator.join(reading(k).split())for k in keys]
 m=subprocess.run([str(D/'font-cost')],input='\n'.join(lines)+'\n',text=True,capture_output=True,check=True)
 first,*other=m.stdout.splitlines();scores=list(map(int,first.split()));assert len(scores)==len(windows)
 nullgold,nullbest=map(list,zip(*[map(int,q.split())for q in other]))
 real=scores[index]
 def rank(ix):
  s=[scores[i] for i in ix]
  return dict(count=len(s),better=sum(x<real for x in s),ties=sum(x==real for x in s),best=min(s),median=median(s))
 def perm(a):
  return dict(count=len(a),n_leq=sum(x<=real for x in a),plus_one=(1+sum(x<=real for x in a))/(1+len(a)),median=median(a),min=min(a),hist=sorted(Counter(a).items()))
 res['results']['with_boundary' if separator else 'joined']={'gold':real,'image_sequence_length':len(lines[len(windows)+1]),'expected_length':len(lines[index+1]),'same_book':rank(range(N)),'nearest':[(k,j,scores[i])for i,(k,j,w)in enumerate(windows[:N])if scores[i]==min(scores[:N])], 'gold_random_key':perm(nullgold),'open_position_random_key':perm(nullbest),'other_manuscripts':{src:rank([i for i,(k,j,w) in enumerate(windows) if src in k])for src in ['Phi_10a135','ONB_4135','ONB_4680']}}
Path('noisy.json').write_text(json.dumps(res,indent=2,sort_keys=True)+'\n')
print({k:(v['gold'],v['same_book'],v['gold_random_key']['plus_one'],v['open_position_random_key']['plus_one']) for k,v in res['results'].items()})
