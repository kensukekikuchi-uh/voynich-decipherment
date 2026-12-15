"""Same line IDs, same order. Never realign words to rescue a score."""
from itbase import read_rows,profile
from decode import RULES,VALID,validate,decode,steps,k_positions
from pathlib import Path
from hashlib import sha256
import json,csv,collections,re
from collections import Counter,defaultdict

def deposited():
 b=Path('decoded.csv').read_bytes()
 assert sha256(b).hexdigest()=='92f9a987b5db8b5f28f532527faa9dc60f241cc2ff520331b1823f34d16a0d53'
 rows=list(csv.reader(b.decode('utf-8-sig').splitlines()))
 assert all(len(r)==2 for r in rows)
 return rows
def align():
 src=list(read_rows())
 folios=0;out=[];face=''
 for label,content in deposited():
  if '.' not in label:
   assert content==''
   face=label[1:-1];folios+=1
   continue
  loc,tag,body,words=src[len(out)]
  assert label==f'<{loc},{tag}>' and loc.split('.')[0]==face
  tokens=re.sub('<[^>]+>','',body.replace('<->','.-.')).split('.')
  tokens=list(filter(None,tokens))
  assert [x for x in tokens if x!='-']==words
  out.append((loc,tag,body,tokens,content.split()))
 assert len(src)==len(out) and folios==225
 return out
def count(ws):return {'tokens':len(ws),'types':len(set(ws)),'characters':sum(map(len,ws))}
def greek(ws):return [q for s in ws if (q:=re.sub('[^Α-Ω]','',s))]
def digest(ws):return sha256('\n'.join(ws).encode()).hexdigest()
def cmp(rows,mode):
 stats=Counter();faces=defaultdict(Counter)
 mismatches=[];shape=[];rights=[];ks=Counter()
 def add(metric,n=1):
  stats[metric]+=n;faces[face][metric]+=n
 for loc,tag,body,src,out in rows:
  face=loc.split('.')[0]
  rep=[];calls=[]
  for t in src:
   if t=='-':rep.append('-');continue
   q=decode(t,mode)
   rep.append(q);rights.append(q)
   if '?' not in q:
    r1,r2=k_positions(t,mode)
    ks.update({'unflagged_known_tokens':1,'written_nonunknown_K':q.count('Κ'),'r1_num':len(r1),'r2_num':len(r2)})
    calls.append((q,r1))
  add('rows');add('source_token_n',len(src)-src.count('-'))
  add('deposit_token_n',len(out)-out.count('-'))
  add('slots_preserved',int(len(src)==len(out)))
  if rep==out:
   add('all_slots_match_even_unknown')
   if '?' not in ''.join(rep):add('row_exact_resolved')
  # Align words strictly by one-based ordinal, only on rows with equal
  # number *and* same positions of figure breaks (no shift allowed).
  if len(src)!=len(out) or [i for i,t in enumerate(src) if t=='-']!=[i for i,t in enumerate(out) if t=='-']:
   add('alignment_withheld_rows')
   add('alignment_withheld_source',len(src)-src.count('-'))
   add('alignment_withheld_deposit',len(out)-out.count('-'))
   shape.append([loc,len(src)-src.count('-'),len(out)-out.count('-'),digest(rep),digest(out)])
   continue
  pos=0
  for w,q,s in zip(src,rep,out):
   if w=='-':continue
   pos+=1
   add('paired_n')
   add('paired_equal_including_unresolved',int(q==s))
   if '?' in q or '?' in s:add('paired_unresolved')
   else:
    add('paired_resolved')
    add('paired_resolved_exact',int(q==s))
    if q!=s:add('paired_resolved_unequal')
    r1,_=k_positions(w,mode)
    if r1:
     add('R1_eligible_paired')
     add('R1_kept_equal',int(q==s))
     add('R1_all_deleted_equal',int(''.join(t for i,t in enumerate(q) if i not in r1)==s))
   if q!=s:
    add('paired_unequal')
    mismatches.append([loc,pos,w,q,s])
 assert stats['paired_n']+stats['alignment_withheld_source']==stats['source_token_n']
 assert stats['paired_n']+stats['alignment_withheld_deposit']==stats['deposit_token_n']
 assert stats['paired_resolved_exact']+stats['paired_resolved_unequal']==stats['paired_resolved']
 return {'stats':stats,'varying_faces':{k:v for k,v in faces.items() if v['rows']>v['all_slots_match_even_unknown']},
 'k_positions':ks,'primary_or_sensitivity_full_raw':count(rights),'generated_Greek_filter':count(greek(rights)),
 'generated_flat_hash':digest(rights),'unpaired_rows_with_hashes':shape,
 'paired_unequal':[list(x) for x in mismatches]}
def run():
 rows=align();allout=[w for *_,out in rows for w in out]
 assert sum(t=='-' for t in allout)==875
 labels=[(a,t,ss,oo) for a,t,_,ss,oo in rows if a.startswith('f68r3.') and t[-2:] in ('La','Ls')]
 cs=[mode for mode in (False,True)]
 st={'validation_passed':validate(),'distinct_inputs':len(RULES),'edition':profile(),
 'ordered_matching_ids':len(rows),'csv_headings':225,'deposit_whitespace':count(allout),
 'deposit_perword_Greek_only':count(greek(allout)),
 'deposit_nonletters':Counter(c for t in allout for c in t if not 'Α'<=c<='Ω'),
 'deposit_nongreek_only_types':Counter(t for t in allout if not re.search('[Α-Ω]',t)),
 'rows_with_encoded_H_editorial_metadata':[r[0] for r in rows if '<@H=' in r[2] and any(s.startswith('@Η=') for s in r[-1])],
 'by_mode':{('residual_c' if m else 'primary'):cmp(rows,m) for m in cs},
 'at_labels':[{'loc':loc,'tag':tag,'surface':s,'primary_outputs':[decode(w) for w in s],'deposited_words':o}
   for loc,tag,s,o in labels]}
 assert st['deposit_perword_Greek_only']==dict(tokens=37864,types=7827,characters=162587)
 return st
if __name__=='__main__':
 st=run()
 Path('comparison.json').write_text(json.dumps(st,sort_keys=True,ensure_ascii=False,indent=2)+'\n')
 for k,d in st['by_mode'].items():print(k,d['stats'], d['k_positions'],list(d['varying_faces'])[:4])
 print('IDs',st['ordered_matching_ids'],st['deposit_perword_Greek_only'])

