#!/usr/bin/env python3
"""Archive's literal character map, exact dictionary contrasts and fixed-position transfer."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import cache
from hashlib import sha256
import html
import itertools as it
import json
from math import comb
from pathlib import Path
import re
from random import Random
import unicodedata as u

P=Path(__file__).resolve().parent
INPUT=json.loads((P/'sources.json').read_text())
H=re.compile('[\u05D0-\u05EA]')
EVA=re.compile('[a-z]+')
FOL=['f51r','f77v','f113r']
PHRASES=[['בית','דין'],['בעל','דין'],['דין','אמת']]
KNOWN=['aiin','daiin','dain']
FINALS=str.maketrans({'ך':'כ','ם':'מ','ן':'נ','ף':'פ','ץ':'צ'})
HARMS="\u25cc"  # typographic carrier, not a letter
def ptext(x): return u.normalize('NFC',x)
def skeleton(s):return ''.join(H.findall(s)).translate(FINALS)
def read(p,k):
 b=p.read_bytes()
 assert sha256(b).hexdigest()==INPUT[k][1],(p,sha256(b).hexdigest())
 return b
def points(c):
 return '\u0591'<=c<='\u05c7' and u.category(c).startswith('M')
def parses(txt):
 # A dictionary root written with hyphens, space, preposition markers and so on isn't
 # silently collapsed to a plain word. Label alternatives separated by "/" are explicit.
 opts=tuple(ptext(l.strip()) for l in html.unescape(txt).split('/'))
 if not all(l and H.search(l) and all(H.fullmatch(c) or points(c) for c in l) for l in opts):
  return ()
 return tuple(sorted(set(opts)))
def heb_values(txt):
 variants=[ptext(x.strip().replace(HARMS,'').replace('+','')) for x in txt.split('/')]
 assert all(x and all(H.fullmatch(c) or points(c) for c in x) for x in variants), (txt,variants)
 return tuple(sorted(set(variants)))
@dataclass(frozen=True)
class Row:
 eva:str
 hebs:tuple
 section:str
 anchor:bool
 anchor_where:str
 rules:tuple
 stars:int

class Engine:
 def __init__(self,pack):
  self.table={r['eva']:heb_values(r['heb']) for r in pack['mapping']}
  assert len(self.table)==len(pack['mapping'])
  self.pref={r['eva']:heb_values(r['heb']) for r in pack['prefixes']}
  self.by_first=defaultdict(list)
  for w in sorted(self.table,key=lambda w:(-len(w),w)):
   self.by_first[w[0]].append(w)
 @cache
 def patterns(self,s,mode):
  if not s: return ((),)
  start=[w for w in self.by_first[s[0]] if s.startswith(w)]
  if mode=='greedy':start=start[:1]
  return tuple((w,*r) for w in start for r in self.patterns(s[len(w):],mode))
 @cache
 def literal(self,s,mode='greedy',base=False):
  return frozenset((skeleton if base else ptext)(''.join(y))
       for p in self.patterns(s,mode) for y in it.product(*(self.table[k] for k in p)))
 @cache
 def have(self,s,mode,base):
  if mode!='prefix_or_any':return self.literal(s,mode,base)
  ans=set(self.literal(s,'any',base))
  norm=skeleton if base else ptext
  for k,v in self.pref.items():
   if s.startswith(k) and len(s)>len(k):
    ans.update(norm(x+y) for x,y in it.product(v,self.literal(s[len(k):],'any',base)))
  return frozenset(ans)
 @cache
 def reverse_nonempty(self,h):
  if not h:return frozenset([''])
  return frozenset(k+suffix
       for k,opts in self.table.items()
       for y in {skeleton(z) for z in opts}-{''}
       if h.startswith(y) for suffix in self.reverse_nonempty(h[len(y):]))

def dictionaries(M,L,raw):
 meta=['eva','heb','section']
 # Raw and build-enriched endpoint can differ in sorting/scoring; compare lexical fields as bags.
 def signature(d):return Counter(tuple(x.get(k,'') for k in meta) for x in d['data'])
 em=signature(L); rr=signature(raw)
 rows=[]; skipped=Counter()
 for x in L['data']:
  w=x.get('eva',''); hs=parses(x.get('heb','') or '')
  if not isinstance(w,str) or EVA.fullmatch(w) is None:
   skipped['non_simple_EVA']+=1
  elif not hs:
   skipped['non_literal_Hebrew']+=1
  else:
   rows.append(Row(w,hs,x.get('section',''),bool(x.get('isAnchor')),x.get('anchorFolio','') or '',tuple(x.get('rulesApplied',[]) or []),x.get('confidenceStars',0)))
 d={'entries_raw':raw['count'],'entries_enriched':L['count'],'literal_rows':len(rows),
    'unique_literal_EVA':len({r.eva for r in rows}),'duplicates_EVA_rows':len(rows)-len({r.eva for r in rows}),'human_spelled_alternatives':sum(len(r.hebs)>1 for r in rows),
    'excluded':skipped,'lexical_fields_difference_bag':sum((em-rr).values())+sum((rr-em).values()),
    'archive_labels':Counter(x.get('readingStatus','') for x in L['data']),'anchor_raw_count':sum(bool(z.get('isAnchor')) for z in L['data'])}
 return rows,d

def predictions(E,rows,L):
 detail={}
 for w in sorted({x for p in PHRASES for x in p}):
  v=E.reverse_nonempty(w.translate(FINALS))
  detail[w]={'zero_free_and_any_split':sorted(v),
             'zero_free_and_greedy_checked':sorted(t for t in v if w.translate(FINALS) in E.literal(t,'greedy',True)),
             'lexicon_preimage':sorted({r.eva for r in rows if w.translate(FINALS) in {skeleton(y) for y in r.hebs}})}
 return {'folio_test_set':FOL,'attested_phrases':PHRASES,'word_preimages':detail,
         'independent_algorithm_check':{'aiin':sorted(E.literal('aiin','greedy',False))},
         'diagnostic_literals':{w:{z:sorted(E.have(w,z,False)) for z in ['greedy','any','prefix_or_any']} for w in KNOWN}}

def dictionary_tests(E,rows,lab):
 outputs={(m,base):[E.have(r.eva,m,base) for r in rows] for m in ('greedy','any','prefix_or_any') for base in (False,True)}
 targets={False:[frozenset(r.hebs) for r in rows],True:[frozenset(skeleton(s) for s in r.hebs) for r in rows]}
 details={}
 for (m,b),vv in outputs.items():
  tag=m+('_skeleton' if b else '_vocalized')
  q=targets[b]
  sel=[False if not w else bool(w & t) for w,t in zip(vv,q)]
  details[tag]={'literal_input_rows':len(rows),'mappable_rows':sum(bool(z) for z in vv),
       'single_distinct_output':sum(len(z)==1 for z in vv),'multiple_distinct_outputs':sum(len(z)>1 for z in vv),
       'hit_rows':sum(sel),'hit_only_one_output':sum(x and len(z)==1 for x,z in zip(sel,vv)),
       'hit_at_anchor_rows':sum(h and r.anchor for h,r in zip(sel,rows)),
       'n_anchor_rows':sum(r.anchor for r in rows),
       'by_section':{k:[len(ix),sum(sel[i] for i in ix)] for k,ix in ((k,[i for i,r in enumerate(rows) if r.section==k]) for k in sorted({r.section for r in rows}))}
       }
 vv=outputs['any',True]; q=targets[True]
 null={}
 for grouped in (True,False):
  idxs=defaultdict(list)
  for j,r in enumerate(rows):
   k=(tuple(sorted(map(len,q[j]))),r.section if grouped else '')
   idxs[k].append(j)
  rng=Random(622512)
  counts=[]
  bag=[z for z in idxs.values() if len(z)>1]
  alone=[z[0] for z in idxs.values() if len(z)==1]
  baseline=sum(bool(vv[i]&q[i]) for i in range(len(rows)))
  fixed=sum(bool(vv[i]&q[i]) for i in alone)
  for _ in range(1999):
   score=fixed
   for ii in bag:
    jj=ii[:];rng.shuffle(jj)
    score+=sum(bool(vv[i]&q[j]) for i,j in zip(ii,jj))
   counts.append(score)
  null['length_and_section' if grouped else 'length_only']={'known_skeleton_lengths':True,'has_singles':len(alone),
   'movable_rows':len(rows)-len(alone),'effective_movable_rows':sum(len(b) for b in bag if len({q[ii] for ii in b})>1),
   'constant_matches_in_singletons':fixed,'mean':sum(counts)/len(counts),'max':max(counts),
   'score':baseline,'p_at_least':(sum(x>=baseline for x in counts)+1)/2000,'hist':sorted(Counter(counts).items())}
 return {'filters':lab,'comparisons':details,'permutation':null,
         'selected_anchor_rows':[[r.eva,r.hebs,r.anchor_where,sorted(E.have(r.eva,'any',True)),sorted(E.have(r.eva,'prefix_or_any',True))] for r in rows if r.anchor]}

def frequencies_hyper(n,f,d):
 assert n>=f and n>=d
 then=comb(n,d)
 return {k:comb(f,k)*comb(n-f,d-k)/then for k in range(max(0,d-n+f),min(f,d)+1)} if then else {0:1.0}

def positions(raw,loose=False):
 for s in raw.decode('utf-8-sig').splitlines():
  m=re.match(r'^<(f\d+[rv])\.(\d+),.P0>\s+(.+)',s)
  if not m or m[1] not in FOL: continue
  f,line,body=m.groups()
  para='<%>' in body
  body=re.sub(r'<![^>]*>|<%>|<\$>','',body)
  # Split blocks at graphics/other tagged breaks. Do not make a newly started group a physical line beginning.
  body=re.sub(r'<[^>]*>','|',body)
  if loose:
   body=re.sub(r'\[([^:\[\]]+):[^\[\]]+\]',r'\1',body)
  blocks=[]
  for b in body.split('|'):
   words=[w for w in re.split(r'[.%,-]' if loose else r'[.%-]',b) if w]
   blocks.append(words)
  yield f,line,para,blocks

def folios(data,E,rows,pred,mode):
 where={}; direct={}
 for r in rows:
  where.setdefault(r.eva,[]).append(r)
 for r in rows:
  target={skeleton(s) for s in r.hebs}
  if E.literal(r.eva,'any',True)&target:
   direct.setdefault(r.eva,True)
 rowstats={f:Counter(lines=0,readable=0,uncertain=0,lookup=0,map_dict_agrees=0,lookup_no_own_anchor=0,map_no_own_anchor=0,daiin=0,
    starts=0,para_starts=0,d_starts=0,d_para_starts=0,ends=0,d_ends=0,pairs=0,all_doubles=0) for f in FOL}
 histo=defaultdict(Counter)
 attached=defaultdict(list)
 coverage_no_own=defaultdict(set)
 found={str(x):{'literal_forward':[],'own_lexicon':[],'literal_one_plus_anchor_lookup':[]} for x in PHRASES}
 cforms={w:[] for w in sorted({w for t in PHRASES for w in t})}
 observed_positive=defaultdict(list)
 predset={w:set(xs['lexicon_preimage']) for w,xs in pred['word_preimages'].items()}
 for f,l,p,blocks in positions(data,mode=='ambig_split'):
  R=rowstats[f];R['lines']+=1
  x=blocks[0][0] if blocks and blocks[0] else ''
  if EVA.fullmatch(x):
   R['starts']+=1;R['para_starts']+=int(p)
   R['d_starts']+=int(x=='daiin');R['d_para_starts']+=int(p and x=='daiin')
  y=blocks[-1][-1] if blocks and blocks[-1] else ''
  if EVA.fullmatch(y):R['ends']+=1;R['d_ends']+=int(y=='daiin')
  for j,B in enumerate(blocks,1):
   for i,w in enumerate(B,1):
    if not EVA.fullmatch(w):
     R['uncertain']+=1
     continue
    R['readable']+=1
    if w=='aiin': observed_positive[f].append([l,j,i])
    for term,found_word in cforms.items():
     from_chars=skeleton(term) in E.literal(w,'any',True)
     from_lex=w in predset[term]
     if from_chars or from_lex:found_word.append([f,l,j,i,w,from_chars,from_lex])
    if w=='daiin':
     R['daiin']+=1
     attached[f].append([l,j,i,j==1 and i==1,p,j==len(blocks) and i==len(B)])
    histo[f][w]+=1
    R['lookup']+=int(w in where);R['map_dict_agrees']+=int(w in direct)
    auth=[r for r in where.get(w,[]) if f not in re.findall(r'f\d+[rv]\d*',r.anchor_where)]
    if auth:
     R['lookup_no_own_anchor']+=1;coverage_no_own[f].add(w)
     R['map_no_own_anchor']+=int(any(E.literal(w,'any',True)&{skeleton(s) for s in r.hebs} for r in auth))
   for i,(a,b) in enumerate(it.pairwise(B),1):
    if not EVA.fullmatch(a) or not EVA.fullmatch(b):continue
    R['pairs']+=1; R['all_doubles']+=int(a==b)
    A0=E.literal(a,'any',True);B0=E.literal(b,'any',True)
    for pair in PHRASES:
     x,y=map(skeleton,pair); rec=[f,l,j,i,a,b]
     D=found[str(pair)]
     if x in A0 and y in B0:D['literal_forward'].append(rec)
     if a in predset[pair[0]] and b in predset[pair[1]]:D['own_lexicon'].append(rec)
     if ((x=='דינ' and a=='daiin' and y in B0) or (y=='דינ' and b=='daiin' and x in A0)):
      D['literal_one_plus_anchor_lookup'].append(rec)
 for f,h in histo.items():
  Q=rowstats[f]
  Q['types']=len(h);Q['types_lookup']=len(set(h)&set(where));Q['types_map_dict_agrees']=len(set(h)&set(direct))
  Q['types_lookup_no_own_anchor']=len(coverage_no_own[f]);Q['aiin']=h['aiin']
 def stat(field,d_field):
  dist={0:1.0}
  for s in rowstats.values():
   q=frequencies_hyper(s['readable'],s[field],s['daiin'])
   s2=defaultdict(float)
   for i,p in dist.items():
    for j,x in q.items():s2[i+j]+=p*x
   dist=s2
  observed=sum(s[d_field] for s in rowstats.values())
  return {'n':sum(s[field] for s in rowstats.values()), 'daiin_in_positions':observed,
          'null_expected':round(sum(i*p for i,p in dist.items()),8),'p_one_sided_at_least':round(sum(p for i,p in dist.items() if i>=observed),10)}
 for f,R in rowstats.items():
  assert R['lookup']>=R['map_dict_agrees'] and R['types_lookup']<=R['lookup'],(f,R)
  assert R['types_lookup']<=R['types'] and R['types_lookup_no_own_anchor']<=R['types_lookup']
 return {'counts':rowstats,'target_positions':dict(attached),'known_mapped_aiin':dict(observed_positive),'phrase_component_candidates':cforms,'attested_pair_matches':found,
         'daiin_start_conditioned':stat('starts','d_starts'),'daiin_marked_paragraph_conditioned':stat('para_starts','d_para_starts')}

def main():
 ap=ArgumentParser();ap.add_argument('mode',choices=('predict','result'));ap.add_argument('source_dir',type=Path);ap.add_argument('transcripts',nargs='*',type=Path)
 a=ap.parse_args()
 X=json.loads(read(a.source_dir/'map.json','map'));Y=json.loads(read(a.source_dir/'lex.json','lex'));Z=json.loads(read(a.source_dir/'lexraw.json','lexraw'));R=json.loads(read(a.source_dir/'rules.json','rules'))
 assert {X['version'],Y['version'],Z['version'],R['version']}=={'9.25.1'}
 E=Engine(X); rows,notes=dictionaries(X,Y,Z)
 predicted=predictions(E,rows,Y)
 if a.mode=='predict':out=predicted
 else:
  assert len(a.transcripts)==3
  freeze= json.loads((P/'PREDICTIONS.json').read_text())
  assert predicted==freeze
  out={'archived_version':X['version'],'declared_missing_letters':X['status']['missingLetters'],'entry_eva_groups':Counter(x['group'] for x in X['mapping']),
   'scope':{'chosen_folios':FOL,'book':{k:a[0] for k,a in INPUT.items()}},
   'lexicon_result':dictionary_tests(E,rows,notes),
   'folio_result':{k:{z:folios(read(p,k),E,rows,freeze,z) for z in ('strict','ambig_split')} for k,p in zip(('ZL3b','IT2a','RF1b-e'),a.transcripts)},
   'archive_rule_labels':{x['id']:x['status'] for x in R['data'] if x['id'] in ('R7','R19','R58')}}
 print(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=1))
if __name__=='__main__':main()
