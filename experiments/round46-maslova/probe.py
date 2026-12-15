#!/usr/bin/env python3
"""Fixed-text checks of Maslova 2026, no medical content or meaning inferred."""
from collections import Counter, defaultdict
import hashlib, json, pathlib, re, sys

here, root=map(pathlib.Path,sys.argv[1:3])
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
assert sha(here/'PLAN.md')=='eeebf037aef50f03f8f38c6a9f209088e0878cb1e3f02676f04d40a2089c471a'
files={
 'ZL':('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
 'IT':('structure/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
 'VT':('structure/VT0e-n.txt','e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426'),
 'RF':('structure/RF1b-e.txt','e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782')}
for e,(f,h) in files.items(): assert sha(root/f)==h,(e,f)
# Paper's published labels and examples, not a reconstructed medical glossary.
A=set('chol chor shol cthol shor daiin sho or koeam'.split())
B=set('chedy shedy qokeedy qokedy aror'.split())
mA=set('chol chor shol cthol sho shor'.split())
mB=set('chedy shedy qokeedy qokedy cheol'.split())
mA1=mA|set('cholkh cholchy chorchey sholkh ctholchy shody shorol'.split())
mB1=mB|set('cheody sheody qokeey cheolchy'.split())
assert len(A)==9 and len(B)==5 and not A&B and not mA1&mB1
gen='sho chol daiin d cthol shol or or koeam'.split()
print_a='sho chol shodan kshy kchy d or chodaiin sho koeam'.split()
print_b='daiin chedy qokeedy shedy qokedy cheol chedy qokeedy'.split()
train={'f1r','f75r','f103r'}
hold={f'f{n}{r}'for n in (24,80,105) for r in 'rv'}

# Return None for an editorial uncertain group. Every boundary represented in the table
# stays explicit; rows never concatenate across a figure or new-line boundary.
def parse(f,commas=False):
 meta={}
 z=[]
 for s in f.read_bytes().decode('latin1').splitlines():
  m=re.fullmatch(r'<(f\d+[rv]\d*)>\s*(.*)',s)
  if m:
   k,d=m.groups()
   L=re.search(r'\$L=([AB])(?:\s|>)',d)
   H=re.search(r'\$H=([0-9@])(?:\s|>)',d)
   meta[k]=(L[1] if L else None,H[1] if H else None);continue
  m=re.fullmatch(r'<(f\d+[rv]\d*)\.(\d+),(.\w\w)>\s*(.*)',s)
  if not m:continue
  k,i,r,x=m.groups()
  x=re.sub(r'<[^>]*>','',x.replace('<->','|').replace('<~>','|'))
  pieces=[[]]
  for p in x.strip().split('|'):
   q=[w.strip()for w in re.split(r'[.,]' if commas else r'\.',p) if w.strip()]
   pieces[-1]=[w if re.fullmatch(r'[a-z]+',w)else None for w in q]
   pieces.append([])
  z.append((k,int(i),r,pieces[:-1]))
 assert set(x[0]for x in z)<=(set(meta))
 return meta,z

def flatten(a):return [y for x in a for y in x]
def native_line(rows,k,l):
 return [(r,p)for f,i,r,p in rows if f==k and i==l]
def len_lcs(a,b):
 prev=[0]*(len(b)+1)
 for x in a:
  nxt=[0]
  for i,y in enumerate(b,1):
   f=(x==y and x is not None)
   nxt.append(prev[i-1]+1 if f else max(nxt[-1],prev[i]))
  prev=nxt
 return prev[-1]
def prefix(a,b):
 return len(a)==len(b) and all(x is not None and y==x for x,y in zip(a,b))
def mcmp(a,b):
 both=Counter(t for t in a if t is not None)&Counter(t for t in b if t is not None)
 return {'len':[len(a),len(b)],'same_index_exact':[i+1 for i,(u,v)in enumerate(zip(a,b))if u is not None and u==v],
   'unmatched_opaque':[sum(t is None for t in a),sum(t is None for t in b)],
   'intersection_with_repeats':sum(both.values()),'order_preserving_LCS':len_lcs(a,b),'whole_equals':prefix(a,b)}
def sideleaf(k):
 return re.match(r'^f\d+',k)[0]
def language_summary(meta,rows,p0):
 app=defaultdict(Counter);freq=Counter();alln=0;readable=0
 for f,i,role,parts in rows:
  if p0 and not role.endswith('P0'):continue
  flat=flatten(parts);alln+=len(flat)
  for token in flat:
   if token is None:continue
   app[f][token]+=1;freq[token]+=1;readable+=1
 by_label=defaultdict(Counter)
 for f,t in app.items():by_label[meta[f][0]].update(t)
 lex_parents={q:defaultdict(set)for q in ('face','leaf')}
 for f,r in app.items():
  label=meta[f][0]
  if label is None:continue
  for w in r:
   lex_parents['face'][w,label].add(f)
   lex_parents['leaf'][w,label].add(sideleaf(f))
 th={}
 for mode,idx in lex_parents.items():
  X={e:{c for c,l in idx if l==e and len(idx[c,l])>=3} for e in 'AB'}
  th[mode]={'>=3_A':len(X['A']),'>=3_B':len(X['B']),
   'A_only_by_ge3':len(X['A']-X['B']),'B_only_by_ge3':len(X['B']-X['A']),
   'shared_ge3':len(X['A']&X['B']),'unique_either':len(X['A']|X['B']),
   'tokens_in_at_least_one_ge3_group':sum(freq[w]for w in X['A']|X['B']),
   'claimed_14_meeting_threshold':sum(w in X['A']|X['B'] for w in A|B)}
 def decode_band(f,X,Y):
  a=sum(app[f][t] for t in X);b=sum(app[f][t]for t in Y)
  return ('A'if a>2*b else 'B'if b>2*a else 'M',a,b)
 classes={}
 for c,X,Y in [('listed_marker_names',mA,mB),('listed_examples_expanded',mA1,mB1)]:
  pool={f for f in app if meta[f][0]in 'AB'} if False else {f for f in app if meta[f][0] in ('A','B')}
  pool-=train
  confusion=Counter((meta[f][0],decode_band(f,X,Y)[0])for f in pool)
  majority=Counter(meta[f][0] for f in pool)
  classes[c]={'known_currier_after_source_faces_removed':len(pool),
   'classified_in_agreement':sum(confusion[(x,x)]for x in 'AB'),'assigned_A_or_B':sum(v for (k,w),v in confusion.items()if w in 'AB'),
   'majority_label_correct_if_assigned_all':max(majority.values(),default=0),
   'same_frequency_swapped_marker_sets_correct':sum(confusion[x,y]for x,y in (('A','B'),('B','A'))),
   'confusion':{k+':'+y:v for (k,y),v in sorted(confusion.items())},
   'fixed_held_faces':{f:{'Currier_and_alphanumeric_scribe':meta[f],'prediction_Acount_Bcount':decode_band(f,X,Y),
                         'wordcount':sum(app[f].values())}
                      for f in sorted(hold) if f in meta}}
   # Auxiliary mode does not assume source example variants morphophonologically equivalent.
 report={'denominator_with_opaque':alln,'readable':readable,'unique_readable':len(freq),'unreadable':alln-readable,
     'threshold_types':th,'literal_named_counts':{w:freq[w]for w in sorted(A|B)},
     'named_14_occurrences':sum(freq[w]for w in A|B),
     'named_14_by_currier':{str(k):{e:sum(v[t]for t in Y)for e,Y in [('A',A),('B',B)]}for k,v in by_label.items()},
     'named_14_coverage_readable':sum(freq[w]for w in A|B)/readable,
     'named_14_coverage_upper_even_if_all_opaque_are_hits':(sum(freq[w]for w in A|B)+alln-readable)/alln,
     'coverage_by_side_above_threshold':{t:{l:len(lex_parents['face'][t,l]) for l in 'AB'}for t in sorted(A|B)},
     'classifiers':classes}
 return report

def phonetic_checks():
 tableA=dict(zip('ج ذ ص ش ك م ن ز ت'.split(),['ch','l','r','sh','cth','l','d','o','{terminal_delete}']))
 tableB=dict(zip('ע ח ש ה ל'.split(),['ch','qo','sh','{final_y}','d']))
 def support(table,intr):
  return [(x,table.get(x))for x in intr]
 printed='qo k e dy'.split()
 return {'declared_A_root_distinct_unlisted':['ر',support(tableA,'جذر')],
 'printed_case_A9_table_letter':'ت','worked_example_deletes_this_distinct_letter':'ر',
 'B_leaf_table_and_given_inserted_e':{'declared_letters':support(tableB,'עלה'),'table_plus_given_e':'chedy'},
 'B_strong_table_only_path':support(tableB,'חזק'),
 'B_strong_final_printed_components':printed,'B_strong_components_join':''.join(printed),
 'B_strong_named_outcome':'qokeedy','matches_named_outcome':''.join(printed)=='qokeedy',
 'B_strong_join_matches_other_lexicon_entry':'qokedy'==''.join(printed),
 'B_strong_listed_same_root_alternate':sorted({'qokeedy','qokedy'})}
ret={'example_phonetics':phonetic_checks(),'printed_generated_vs_printed_label_for_f1r1':mcmp(gen,print_a),'editions':{}}
for e,(f,h) in files.items():
 ed={}
 for n,flag in [('dots_with_opaque_comma',False),('explicit_comma_split',True)]:
  meta,rows=parse(root/f,flag)
  f1=flatten(native_line(rows,'f1r',1)[0][1]); f75=flatten(native_line(rows,'f75r',1)[0][1])
  ed[n]={'all_roles':language_summary(meta,rows,False),'P0_only':language_summary(meta,rows,True),
     'source_f1r_l1':f1,'source_f75r_l1':f75,
     'reversed_generated_vs_actual_f1r_l1':mcmp(gen,f1),'printed_f1r_line_vs_actual_f1r_l1':mcmp(print_a,f1),
     'printed_f75r_line_vs_actual_f75r_l1':mcmp(print_b,f75),
     'f1r_exact_other_physical_rows':[(x,i) for x,i,r,p in rows if x=='f1r' and any(prefix(q,print_a) for q in p)],
     'source_forms_on_held':{f:sorted(Counter(x for ff,i,r,p in rows if ff==f and r.endswith('P0')
             for x in flatten(p) if x in A|B).items())for f in sorted(hold)}}
 ret['editions'][e]=ed

assert len(gen)==9 and len(print_a)==10 and mcmp(gen,print_a)['same_index_exact']==[1,2,7]
assert mcmp(gen,print_a)['intersection_with_repeats']==5 and len_lcs(gen,print_a)==5
assert len_lcs(['a','b'],['b','a'])==1 and len_lcs([None],[None])==0
print(json.dumps(ret,indent=2,ensure_ascii=False,sort_keys=True))
