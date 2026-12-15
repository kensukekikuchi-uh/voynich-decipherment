"""Supplement after initial lock. Only literal-reading external data; no imports thereof."""
from decode import decode,RULES,FINAL,VALID,steps
from comparison import align,count,greek
from pathlib import Path
from hashlib import sha256
from collections import Counter,defaultdict
from inverse import inverse
import ast,json,re,unicodedata

def literal_table():
 b=Path('reference-unexecuted.txt').read_bytes()
 assert sha256(b).hexdigest()=='1ef858928923898c624352c1a9ce387da3adfbcda4488201796d9e471491c43c'
 ref=ast.parse(b)
 assignments=[t for t in ref.body if isinstance(t,ast.Assign) and len(t.targets)==1 and isinstance(t.targets[0],ast.Name) and t.targets[0].id in {'RULES_4CHAR','RULES_3CHAR','RULES_2CHAR','RULES_1CHAR'}]
 assert len(assignments)==4
 vals={k:v for a in assignments for k,v in ast.literal_eval(a.value).items()}
 # These two assignments were separately hard-coded by the independent
 # archive script as final-context conditionals. Remaining unknowns are
 # bracketed there. Never run that downloaded script.
 vals.update(l='Λ',ay='Ζ')
 missing=sorted(set(RULES)-set(vals))
 assert missing==list('cvxz') and all(RULES[k]==v for k,v in vals.items())
 return missing
def metrics(ts):
 # Preserve same per-token handling as the public statistics script on
 # the text column only, NOT a whole CSV dumped into its text mode.
 text=' '.join(ts)
 x=''.join(c for c in unicodedata.normalize('NFD',text) if unicodedata.category(c)!='Mn').upper()
 words=''.join(c for c in x if c.isalpha() or c.isspace()).split()
 assert words==greek(ts)
 return count(words)
def run():
 missing=literal_table()
 ids=[];before=[];after=[];examples={};marked=Counter();n=0;faces=Counter()
 coverage=Counter();aligned=defaultdict(list)
 for loc,tag,body,src,out in align():
  before.extend(out)
  marks=re.findall(r'<(@H=[23])>',body)
  if marks:
   expected=marks[0].replace('H','Η')
   assert len(marks)==1 and out[0]==expected
   replaced=out[1:]
   rep=[decode(w,True) if w!='-' else '-' for w in src]
   assert rep==replaced
   ids.append([loc,marks[0],out[0],len(rep)])
   after.extend(replaced)
  else:
   assert not any('@' in t for t in out)
   after.extend(out)
  for x in src:
   if x=='-': continue
   mm=[u for i,u,v,st in steps(x,True) if u in missing]
   if mm:
    n+=1;marked.update(mm)
  if len(src)!=len(out) or [i for i,t in enumerate(src) if t=='-']!=[i for i,t in enumerate(out) if t=='-']: continue
  pos=0
  for x,y in zip(src,out):
   if x=='-':continue
   pos+=1
   yy=decode(x,True)
   if '?' in (yy+y):continue
   if yy!=y:
    faces[loc.split('.')[0]]+=1
   else:
    aligned[y].append((x,f'{loc}:{pos}'))
    if x in ('ol','os','aiin','aiy') and x not in examples and not loc.startswith(('f1r.','f68r3.')):
     examples[x]=[f'{loc}:{pos}',y]
 assert len(ids)==2 and len(examples)==4
 for y,ls in aligned.items():
  distinct={w for w,p in ls}
  assert len(distinct)<=inverse(y,True)[0]
  coverage['aligned_matches']+=len(ls)
  if len(distinct)>1:
   coverage['multiple_y']+=1
   coverage['x_in_multiple_y']+=len(distinct)
   coverage['tokens_in_multiple_y']+=len(ls)
   coverage['min_reverse_errors']+=len(ls)-max(Counter(w for w,p in ls).values())
 category=Counter()
 for y,ls in aligned.items():
  for x,p in ls:
   if x in examples:category[x]+=1
 return {'input':metrics(before),'without_two_editorial_tokens':metrics(after),
         'editorial_witness_loc_marker_deposit_restcount':ids, 'resolved_residual_c_unequal':faces,
         'surfaces_unhandled_in_independent_reference':missing,'words_touching_unhandled_units':n,
         'occurrences_unhandled_in_reference':marked,
         'residual_c_exact_aligned_reverse':coverage,'residual_c_exact_witnesses':examples,
         'residual_c_exact_frequencies':category}
if __name__=='__main__':
 st=run()
 data=json.dumps(st,sort_keys=True,ensure_ascii=False,indent=2)+'\n'
 Path('supplement.json').write_text(data);print(st)

