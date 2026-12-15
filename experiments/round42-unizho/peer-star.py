from pathlib import Path
from collections import Counter,defaultdict
from hashlib import sha256
from fractions import Fraction
from html import unescape
import gzip,json,math,re,sys
HI='6d24acd00e2fdeb5c7947bc5287221916fc7f8c34078c02ab1987d5f3f2e55fd'
HI_PART='046975aaf2f2596f036936fc75d46a2c9d9b05c354c4896923dd2b8f1677faba'
TX='d29491a847529ff0b5fcff8b51e707b59e093c9629ce0cf2e179c6c8d65d52da'
WANT=('f75r','f75v','f76r','f78r')
def pub(html):
 face=None;number=None;out={}; odd=[]
 pattern=re.compile(r'<(h2|h3|li)\b[^>]*>(.*?)</\1>',re.I|re.S)
 for m in pattern.finditer(html):
  tag=m[1].lower()
  s=unescape(re.sub(r'<[^>]+>','',m[2])).strip()
  if tag=='h2':
   face=(name[0] if (name:=re.findall(r'\bf\d+[rv]\b',s.lower())) and name[0] in WANT else None)
   number=None
  elif tag=='h3':
   n=re.fullmatch(r'Line\s+(\d+)',s,re.I)
   number=int(n[1]) if n else None
  elif face and number is not None and s.startswith('概念マッピング:'):
   tok=[x.strip('*') for x in s.split(':',1)[1].split()]
   key=(face,number)
   assert key not in out,key
   out[key]=tok
   for i,t in enumerate(tok,1):
    if not re.fullmatch(r'(?:\[[a-z*]+\]|【[^】]+】)',t):odd.append((face,number,i,t))
 return out,odd
def evt(raw):
 ix=re.compile(r'^<(f\d+[rv]\d*)\.(\w+)\.(\d+);(\w+)>\s*(.*)$')
 for li in raw.splitlines():
  m=ix.match(li)
  if m and m[1] in WANT:
   yield (m[1],int(m[3])),m[2],m[4],m[5]
def transcriptions(raw,mode):
 out=defaultdict(list); seen=defaultdict(set)
 for key,s,w,p in evt(raw):
  if mode=='P-H' and (s,w)!=('P','H') or mode=='P-only' and s!='P':continue
  if mode!='no-labels':p=re.sub(r'\{label:([^{}]+)\}',lambda m:'.'+m[1]+'.',p)
  p=re.sub(r'\{[^{}]*\}','',p)
  p=re.sub(r'[^a-z.,= -]','',p)
  words=[x for x in re.split(r'[.,= -]+',p) if x]
  for i,x in enumerate(words):
   if mode=='no-dedup' or (i,x) not in seen[key]:out[key].append(x)
   seen[key].add((i,x))
 return dict(out)
def literals(t):
 return [(i,g[1:-1])for i,g in enumerate(t) if re.fullmatch(r'\[[a-z*]+\]',g)]
def comparable(ts,cs):
 return len(ts)==len(cs) and all(ts[i]==v for i,v in literals(cs))
def line_order_opp(ts,cs):
 if not comparable(ts,cs) or not literals(cs):return None
 n=len(ts); cc=Counter(ts); f=Fraction(1)
 for _,w in literals(cs):
  f*=Fraction(cc[w],n);cc[w]-=1;n-=1
 return f
def counter(rows,src,wordmap):
 matched={k for k,v in rows.items()if comparable(src.get(k,[]),v)}
 informative={k for k,v in rows.items() if literals(v)}
 r={'rows':len(rows),'rows_equal_length':sum(len(v)==len(src.get(k,[]))for k,v in rows.items()),
    'matched_rows':len(matched),'with_literals_count':len(informative),'matched_with_literals':len(matched&informative),
    'not_matching_length_and_literals':sorted(k[1]for k in rows if k not in matched)}
 pairs=[(k,i,w,o) for k,line in rows.items() for i,(w,o) in enumerate(zip(src.get(k,[]),line),1) if w in wordmap]
 r['known_dictionary_slots_all_available_aligned_prefixes']=len(pairs)
 r['matching_dictionary_slots_all_available_aligned_prefixes']=sum(wordmap[w]==o for k,i,w,o in pairs)
 q=[(k,i,w,o) for k,i,w,o in pairs if k in matched]
 r['known_dictionary_slots_matched_rows_only']=len(q)
 r['matching_dictionary_slots_matched_rows_only']=sum(wordmap[w]==o for k,i,w,o in q)
 r['dictionary_mismatches_including_other_rows_addresses']=[(k[1],i) for k,i,w,o in pairs if wordmap[w]!=o]
 r['source_ordinals_not_in_publication']=sorted(k[1] for k in src if k[0] in {j[0]for j in rows} and k not in rows)
 probs=[line_order_opp(src.get(k,[]),rows[k]) for k in sorted(matched&informative)]
 r['conditional_order_informative_rows']=len(probs)
 r['independent_permutation_order_mean_log2p']=sum(math.log2(q.numerator)-math.log2(q.denominator) for q in probs)/len(probs) if probs else None
 return r
api=Path(sys.argv[1]).read_bytes();data=Path(sys.argv[2]).read_bytes()
assert sha256(api).hexdigest()==HI and sha256(data).hexdigest()==TX
text=json.loads(api)['article']['body_html']
assert sha256(text.encode()).hexdigest()==HI_PART
rows,odd=pub(text)
raw=gzip.decompress(data).decode('iso8859-1')
guess=transcriptions(raw,'locked')
train={k:v for k,v in rows.items() if k[0]=='f75r' and k[1] in range(1,7)}
assert len(train)==6, len(train)
assert all(comparable(guess.get(k,[]),v) for k,v in train.items())
words=defaultdict(set)
for k,v in train.items():
 for t,o in zip(guess[k],v):words[t].add(o)
assert len(words)==81 and all(len(x)==1 for x in words.values()),(len(words),[len(x)for x in words.values()])
map_={k:next(iter(o))for k,o in words.items()}
all_checks={}
for f in WANT[1:]:
 selected={k:v for k,v in rows.items()if k[0]==f}
 assert selected
 all_checks[f]={}
 for mode in ('locked','P-H','P-only','no-dedup','no-labels'):
  z=guess if mode=='locked' else transcriptions(raw,mode)
  all_checks[f][mode]=counter(selected,z,map_)
print(json.dumps({'spec_original_sha':'90b9a989b24dbf80e87995c09877d70bcc9f725f4e06381e7a0a33c7d1e4e12e',
 'train_rows':len(train),'train_types':len(map_),'unexpected_nonclass_nonliteral_slots':[(f,i,j)for f,i,j,x in odd],'per_face':all_checks},ensure_ascii=False,indent=1))
