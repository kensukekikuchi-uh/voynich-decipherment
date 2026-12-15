#!/usr/bin/env python3
"""Independent source-constrained replication of R52; no producer script imports."""
import argparse
import ast
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
from itertools import pairwise
import json
from pathlib import Path
from random import Random
import re

P=Path(__file__).resolve().parent
ORIGIN=P.parent/'round52-ocs-transfer'
VOW=set('АОУЕИЫ')
SOFT=set('ЗМДЦ')
TRANS=str.maketrans({'і':'и','ѹ':'у','ꙋ':'у','ꙑ':'ы'})
ANCHOR=set(['ydy','dan','dal','kol'])
PAIRS={'ZL':'m47fixzl.txt','IT':'IT2a-n.txt','RF':'RF1b-e.txt','VT':'VT0e-n.txt'}
PAT=re.compile(r'<f(\d+)([rv])\.(\d+),.(P[^>])>(.*)')
FIELDS=('norm','comma_split','bracket_unknown','digits','strict_and_comma')

def hashed(path):
 return sha256(path.read_bytes()).hexdigest()

def literal_assign(code,symbol):
 return next(ast.literal_eval(x.value) for x in ast.parse(code).body if isinstance(x,ast.Assign) and any(isinstance(t,ast.Name) and t.id==symbol for t in x.targets))

def normalize(s): return s.lower().translate(TRANS).upper()
def bare(s):return s.replace('Ь','').replace('Ъ','')

def indexed_ocs(path):
 # CoNLL sentences are blank-line-separated; entry i is the original integer ID.
 for block in path.read_text().strip().split('\n\n'):
  sent=next((h[12:] for h in block.splitlines() if h.startswith('# sent_id = ')),None)
  rows=[r.split('\t') for r in block.splitlines() if re.match(r'^\d+\t',r)]
  if rows:
   assert sent is not None
  yield sent,rows

@dataclass(frozen=True)
class Token:
 locator:str
 segment:int
 index:int
 form:str
 coded:str
 def ref(self):return [self.locator,self.segment,self.index,self.form]
 @property
 def leaf(self):return self.locator.split('.')[0]

def main():
 ap=argparse.ArgumentParser()
 ap.add_argument('source_dir',type=Path)
 args=ap.parse_args()
 D=args.source_dir
 expected='cbbea9b2f8b9fd93eba0b58c29fd6fa72b9e3268029df101ccd283271a34463e'
 assert hashed(ORIGIN/'SHA256SUMS')==expected
 manifest=json.loads((ORIGIN/'sources.json').read_text())
 hashes={f:hashed(D/f) for f in manifest}
 assert hashes=={f:v['sha256'] for f,v in manifest.items()}
 code=(D/'m51pa1.py').read_text()
 glyph=literal_assign(code,'PER_ANKH_DATABASE')
 onset={s.upper() for s in literal_assign(code,'ALLOWED_ONSETS')}
 sounds=set(glyph.values())
 def restore(r,onset=onset):
  out=[]
  for i,x in enumerate(r):
   out.append(x)
   y=r[i+1] if i+1<len(r) else None
   if x not in VOW and not (y in VOW or x+(y or '') in onset):
    out.append('ь' if y and x in SOFT else 'ъ')
  return ''.join(out).upper()
 def glyph_to_sound(w):return ''.join(glyph[c] for c in w)
 def spell(w):return restore(glyph_to_sound(w))
 targets={spell(a) for a in ANCHOR}
 def phonotactic(w):return bool(bare(w)) and set(bare(w))<=sounds
 def ocs_indices(file):
  tokens=Counter()
  original=defaultdict(list)
  tagged={}
  for sent,rows in indexed_ocs(D/file):
   if not rows:continue
   if sent=='251641':tagged[sent]=rows
   a=[(int(r[0]),normalize(r[1])) for r in rows]
   tokens.update(word for _,word in a)
   for (i,w),(j,x) in pairwise(a):
    if j==i+1:original[w,x].append((sent,i))
  return tokens,original,tagged
 vocab,train,target_data=ocs_indices('m51ocs0.conllu')
 tests,blind,_=ocs_indices('m51ocs1.conllu')
 pairs=set(train)
 dictionary={w for w in vocab if phonotactic(w) and len(bare(w))>=3}
 vl={w for w in vocab if phonotactic(w)}
 def pos_control(tab,anchor,cutoff):
  f=[(a,b,k) for (a,b),ids in tab.items() if not anchor or a in targets or b in targets for k in ids]
  g=[(a,b,h) for a,b,h in f if phonotactic(a) and phonotactic(b) and min(len(bare(a)),len(bare(b)))>=cutoff]
  folded=[((restore(bare(a)),restore(bare(b))),h) for a,b,h in g]
  return dict(opportunities=len(f),eligible=len(g),in_train_before=sum((a,b) in pairs for a,b,_ in g),in_train_after=sum(ab in pairs for ab,h in folded),
              examples=[[ab,h,train[ab][0]] for ab,h in folded if ab in pairs][:1])

 def extract(file,mode):
  res=defaultdict(list)
  for raw in (D/file).read_bytes().decode('latin-1').splitlines():
   m=PAT.fullmatch(raw)
   if not m:continue
   s,face,line,p,chunk=m.groups()
   if not (3<=int(s)<=56 or s=='2' and face=='v'):continue
   loc=f'f{s}{face}.{line}'
   chunk=chunk.replace('<->','|').replace('<~>','|')
   chunk=re.sub(r'<[^>]*>','',chunk).strip()
   chunk=re.sub(r'\[([^]:]+):[^\]]+\]', r'?' if mode in ('bracket_unknown','strict_and_comma') else r'\1', chunk)
   chunk=re.sub(r"[{}!']", '', chunk)
   chunk=chunk.replace(',','.' if mode in ('comma_split','strict_and_comma') else '')
   chars='[a-z789]+' if mode=='digits' else '[a-z]+'
   for part,content in enumerate(chunk.split('|'),1):
    rawtokens=[s for s in content.split('.') if s]
    for i,w in enumerate(rawtokens,1):
     v=spell(w) if re.fullmatch(chars,w) and set(w)<=set(glyph) else ''
     res[(loc,part)].append(Token(loc,part,i,w,v))
  return res

 def stats(group,mode):
  slots=[p for seq in group.values() for p in seq]
  idx={s:i for i,s in enumerate(slots)}
  assert len(idx)==len(slots)
  edges=[(a,b) for col in group.values() for a,b in pairwise(col)]
  start=[(x,y) for x,y in edges if x.form in ANCHOR or y.form in ANCHOR]
  def summarise(coll,minimum):
   good=[(a,b) for a,b in coll if a.coded and b.coded and min(len(a.form),len(b.form))>=minimum]
   hit=[(a,b) for a,b in good if (a.coded,b.coded) in pairs]
   return dict(opportunities=len(coll),eligible=len(good),two_words_in_vocab=sum(a.coded in vl and b.coded in vl for a,b in good),
    hits=[[a.ref(),b.ref(),[a.coded,b.coded]] for a,b in hit],distinct=len({(a.coded,b.coded) for a,b in hit}))
  L=summarise(start,1);for_all=summarise(edges,3)
  needed={(r.leaf,min(6,len(r.form))) for x,y in start for r in (x,y)}
  indep=defaultdict(list)
  for j,p in enumerate(slots):
   key=(p.leaf,min(6,len(p.form)))
   if p.coded and p.form not in ANCHOR and key in needed:indep[key].append(j)
  edgeidx=[(idx[x],idx[y]) for x,y in start]
  perm=Random(521008)
  base=[p.coded for p in slots]
  observed=len(L['hits'])
  better=Counter()
  for rnd in range(1999):
   new=base[:]
   for k in sorted(needed):
    ids=indep[k]
    if len(ids)<2:continue
    values=[base[i] for i in ids];perm.shuffle(values)
    for i,b in zip(ids,values):new[i]=b
   c=sum((new[i],new[j]) in pairs for i,j in edgeidx)
   better[c]+=1
  freq=Counter(p.form for p in slots if p.coded and len(p.form)==3 and p.coded in dictionary)
  l3=[p.form for p in slots if p.coded and len(p.form)==3]
  l4=[p for p in slots if p.coded and len(p.form)>=4]
  q=sorted({line.split('.')[0] for line,part in group})
  return dict(segments=len(group),leaves=len(q),nominal_missing=sorted({f'f{i}{side}' for i in range(2,57) for side in 'rv' if (i,side)!=(2,'r')}-set(q)),
    all_positions=len(slots),anchor_forms=dict(Counter(x.form for x in slots if x.form in ANCHOR)),anchored=L,full=for_all,
    null_hist=sorted(better.items()),p_order=(1+sum(n for k,n in better.items() if k>=observed))/2000,
    length3=dict(eligible=len(l3),hit=sum(freq.values()),types=len(freq),da={k:v for k,v in freq.items() if k.startswith('da')}),
    length4up=dict(eligible=len(l4),hit=sum(p.coded in dictionary for p in l4),hit_types=len({p.form for p in l4 if p.coded in dictionary})),
    f23v9=[[t.form,t.coded] for t in group[('f23v.9',1)]])
 results={edition:{mode:stats(extract(file,mode),mode) for mode in FIELDS}
            for edition,file in PAIRS.items()}
 actual=json.loads((ORIGIN/'result.json').read_text())
 for e,xs in results.items():
  a,b=xs['norm'],actual[e]
  assert (a['leaves'],a['all_positions'])==(b['n_folios'],b['n_total'])
  assert a['full']['eligible']==b['general_3up']['eligible']
  assert len(a['full']['hits'])==b['general_3up']['n_hits']
  assert a['anchored']['eligible']==b['anchor_plus_any']['eligible']
  assert a['p_order']==b['p_order']
  assert a['null_hist']==[tuple(x) for x in b['order_null_hist']]
 def short_null():
  zi=extract(PAIRS['ZL'],'norm')
  u=Counter(glyph_to_sound(t.form) for seg in zi.values() for t in seg if t.coded and len(t.form)==3)
  kept={}
  for label,fix in [('canonical',set()),('observed_da_fixed_diagnostic',{'Д','А'})]:
   pool=[sorted(b-fix) for b in (sounds & VOW, sounds - VOW)]
   p=Random(510815)
   result=[]
   for trial in range(1999):
    table={}
    for q in pool:
     to=q[:]
     p.shuffle(to)
     table.update(zip(q,to))
    cc=str.maketrans(table)
    result.append(sum(n for w,n in u.items() if restore(w.translate(cc)) in dictionary))
   obs=sum(n for w,n in u.items() if restore(w) in dictionary)
   kept[label]={'observed':obs,'null_trials':len(result),'null_ge':sum(v>=obs for v in result),
        'p_plus_one':(1+sum(v>=obs for v in result))/2000,'null_min':min(result),'null_max':max(result),
        'null_mean':round(sum(result)/len(result),6),'null_hist':sorted(Counter(result).items())}
  assert kept['canonical']['p_plus_one']==actual['ZL']['length3']['p']
  return kept
 out=dict(short_null=short_null(),source_manifest_sha256=expected,inputs=hashes,letter_rules={'d':glyph['d'],'a':glyph['a'],'l':glyph['l'],'r':glyph['r'],'hypothetical_third':{w:spell(w) for w in ('dar','das','dan','dal')}},
    earliest_test={
     'using_fixed_anchors':pos_control(blind,True,1),'general_3up':pos_control(blind,False,3),
     'OCS_hits_count_and_locus':train[('ДАЛЪ','ДАРЪ')],
     'nearby_and_optional_third':{f'{a}.{b}':{'spells':[spell(a),spell(b)],'train_hits':train.get((spell(a),spell(b)),[])} for a,b in [('otshy','dal'),('dal','dar'),('dal','das'),('dal','dan'),('dal','dal'),('dar','oldar')]},
     'OCS_context':[[t[0],t[1],t[2],t[3],t[6],t[7]] for t in target_data['251641'] if 12<=int(t[0])<=21]
    },results=results)
 print(json.dumps(out,sort_keys=True,indent=1,ensure_ascii=False))
if __name__=='__main__':main()
