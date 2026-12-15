"""IVTFF and real representative corpora, independent counts and generous window controls."""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
from functools import lru_cache
import os,json,re,hashlib,zipfile,math
import gate as G
root=Path(os.environ.get('VM_ROOT',Path(__file__).resolve().parent.parent))
rk=Path(os.environ.get("VM_RK",root.parent/'voy_source'/'643b881b2937bae8193814d8ff5d6e99a48bf7c5.zip'))
files={
 'IT':('structure/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
 'ZL':('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
 'RF':('structure/RF1b-e.txt','e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782')}
DEMO=['f'+x+'chys'for x in ('a','e','i','o','')]
TARGET=sorted(set(G.MSTONE)|set(G.MATH)|set(DEMO))
@lru_cache(None)
def pattern(w):return re.compile(''.join('['+c+r'\?]'for c in w))

def rawlines(which):
 rel,expected=files[which];raw=(root/rel).read_bytes()
 assert hashlib.sha256(raw).hexdigest()==expected
 d={}
 for row in raw.decode('latin1').splitlines():
  if not (m:=re.match(r'^<(f[^.>]+[.]\d+)(?:[,;][^>]*)?>\s*(.+)$',row)):continue
  locus,body=m.groups(); assert locus not in d
  d[locus]=re.sub(r'<[^>]*>','',body.lower().replace('<->','.').replace('<~>','.'))
 assert len(d)==sum(bool(re.match(r'^<f[^.>]+\.',s))for s in raw.decode('latin1').splitlines())
 return d

def variants(s):
 # Every IVTFF alternative *within one locus*; not guessing lost paragraphs.
 s=re.sub(r'@\d+;','?',s)
 s=re.sub(r"[{}']",'',s)
 fields=re.split(r'\[([^\[\]]*)\]',s)
 sets=[t.split(':')if j%2==1 else [t]for j,t in enumerate(fields)]
 for seq in product(*sets):
  joined=''.join(seq)
  assert re.fullmatch('[a-z?,.]*',joined),joined
  yield joined

def terms(s,join):
 s=s.replace(',',''if join else '.')
 return [w for w in s.split('.')if w]

def target_locus(w,loc):
 if w not in G.MSTONE:return False
 scope=G.MSTONE[w][1]
 if '-'in scope:
  if (m:=re.match(r'f(\d+)[rv]',loc))is None:return False
  lo,hi=map(int,re.findall(r'\d+',scope))
  return lo<=int(m[1])<=hi
 return scope==(loc if '.'in scope else loc.split('.')[0])

def wordsum(v):
 n=v.total(); k=len(v);top=sum(c for w,c in v.most_common(5000)); limit=n-max(0,k-5000)
 assert top<=limit
 return {'n':n,'types':k,'singletons':sum(c==1 for c in v.values()),
    'optimistic_5k':top,'loose_5k_limit':limit,
    '5k_percent':round(100*top/n,5)}
def rkcount():
 assert hashlib.sha256(rk.read_bytes()).hexdigest()=='c33644b563e4b3249c7c11a17b93d55390f499da33f9f7b79e31aa3f79672c91'
 with zipfile.ZipFile(rk)as z:
  raw=z.read(next(t for t in z.namelist()if t.endswith('/voy.ann.wds')))
  v=Counter(w for row in raw.decode().splitlines()if row.startswith('<')for w in row.split('>',1)[1].split())
 assert len(v)==8114 and v.total()==37919
 return dict(wordsum(v),sha256=hashlib.sha256(raw).hexdigest())

def recognized(s):
 return re.fullmatch(r'[a-z]+',s)is not None
def scan(which):
 lines=rawlines(which)
 # Empty: zero hits, never a wildcard. Exact under selected spelling vs sensitivity.
 wide={w:{k:[]for k in ('expanded_word','run','run_with_single_wildcard')}for w in TARGET}
 for locus,s in lines.items():
  anyword=set();runs=set()
  for var in variants(s):
   anyword.update(terms(var,True));anyword.update(terms(var,False))
   runs.add(re.sub('[.,]','',var))
  for w in TARGET:
   if w in anyword:wide[w]['expanded_word'].append(locus)
   if any(w in r for r in runs):wide[w]['run'].append(locus)
   if any(pattern(w).search(r)for r in runs):wide[w]['run_with_single_wildcard'].append(locus)
 out={'lines':len(lines),'sensitivity':wide}
 for join in (False,True):
  seq=[(k,w)for k,s in lines.items()for w in terms(s,join)]
  v=Counter(w for _,w in seq if recognized(w));u=len(seq)-v.total()
  tokens=Counter(w for _,w in seq)
  # all unparsed positions for a generous ceiling; selected proper spellings still count
  # only once per type.
  summary=wordsum(v);cap=summary['optimistic_5k']+u
  def hits(f):return sum(c for w,c in v.items()if f(w))
  P=lambda w: G.engine(w)[0]is None
  C=lambda w: P(w) and not G.engine(w)[2]
  use={}
  for mode,size in [('engine',hits(P)),('assigned',hits(C)),
     ('S3_one_plus_optional_bridge',hits(lambda w:any(form[2]in G.SHORT for form in G.mathforms(w)))),
     ('S3_any_EVA_string',hits(lambda w:bool(G.mathforms(w))))]:
   use[mode]={'matched':size,'percent_of_readable':round(100*size/v.total(),5),
              'percent_incl_all_unsure_as_match':round(100*(size+u)/len(seq),5)}
  vlist={w:[] for w in TARGET}
  for k,w in seq:
   if w in vlist:vlist[w].append(k)
  count={w:{'all':len(loc),'claimed':sum(target_locus(w,k)for k in loc)if w in G.MSTONE else None,
            'hits':loc,'loci_in_scope':sum(target_locus(w,k)for k in lines)if w in G.MSTONE else None}for w,loc in vlist.items()}
  summary.update(all_rows=wordsum(tokens),n_uncertain=u,upper_5k_all_uncertain_correct=cap,
       upper_5k_pct=round(100*cap/len(seq),5),status=use,targets=count,
       first_ten_readable=[(k,w,P(w))for k,w in seq[:60]if recognized(w)][:10],
       incipit_hard=[(k,w)for k,w in seq if k=='f1r.1'],
       incipit_exact=terms(lines['f1r.1'],join)==G.LINE,
       incipit_with_alternative=any(terms(t,join)==G.LINE for t in variants(lines['f1r.1'])))
  out['join'if join else 'split']=summary
 return out

def main():
 n,m,k=37919,8114,5000
 res=dict(check=G.internal(), Reddy_Knight_Currier=rkcount(),
   milestones={w:dict(idx=idx,scope=scope)for w,(idx,scope) in G.MSTONE.items()},
   scalar_bound={'N':n,'M':m,'K':k,'top':n-m+k,'max_percent':100*(n-m+k)/n,
       'min_total_types_for_atleast_976':m-(n*24//1000),
       'min_extra_for_atleast_976':m-k-(n*24//1000),
       'min_extra_rounded':m-k-(n*245//10000),
       'min_N_for_exactly_976_or_more':math.ceil((m-k)*1000/24)},
   code={w:G.etrace(w)for w in sorted(set(TARGET+G.BAD+G.LINE))},
   math={w:G.mathres(w)for w in sorted(set(G.MATH)|set(G.MSTONE))},
   editions={which:scan(which)for which in files},
   opening=G.LINE,negatives=G.BAD,family=DEMO)
 assert all(G.engine(w)[1]==G.engine('fachys')[1] for w in DEMO)
 print(json.dumps(res,indent=2,sort_keys=True,ensure_ascii=False))
if __name__=='__main__':main()
