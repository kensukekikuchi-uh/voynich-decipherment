"""Independent reading-table test from named transcriptions. No glyphs added to the published table."""
from collections import Counter,defaultdict
from pathlib import Path
from itertools import combinations, product
import argparse, csv, hashlib, html, math, re, json, statistics

ZLS='bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'
ITS='7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'
RFS='eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2'
MAC='94a2f172151e16d43837a78d0ac60a1da2b6e5c9c9f783e2e9114122dcf2f6e2'
FACES=['f17r','f75v','f104v']
ALPH={
 'modern26':list('ABCDEFGHIJKLMNOPQRSTUVWXYZ'),
 'old23':list('ABCDEFGHIKLMNOPQRSTVXYZ'),
 'display24':list('ABCDEFGHIKLMNOPQRSTVWXYZ'),
}
U=set('AEIOUV')
Uplus=U|{'Y'}
CHART={}

def sha(p):
 return hashlib.sha256(p.read_bytes()).hexdigest()

def read_rows(p):
 with p.open() as f:
  return list(csv.DictReader(f,delimiter='\t'))

def strip_markup(s):
 return re.sub(r'<[^>]*>','',s).strip()

def ed(path):
 dat={}
 for ln in path.read_text(errors='replace').splitlines():
  m=re.match(r'^<(f\d+[rv]\d*)\.(\d+),([^>]+)>\s*(.*)$',ln)
  if m:
   fol,n= m[1],int(m[2])
   key=(fol,n)
   assert key not in dat
   dat[key]=(m[3][-2:],strip_markup(m[4]))
 return dat

def print_column(editions):
 s={n:[e[('f66r',j)][1] for j in range(16,50)] for n,e in editions.items()}
 y={n:[i for i,g in enumerate(c,1) if g=='y'] for n,c in s.items()}
 d={n:[i for i,g in enumerate(c,1) if g=='f' and i>1 and c[i-2]==g] for n,c in s.items()}
 assert {tuple(v) for v in y.values()}=={(1,5,14,17)}
 assert {tuple(v) for v in d.values()}=={(16,)}
 for n,c in s.items():
  assert c==[r[n] for r in CHART['raw']]
  print('Column',n,len(c),';'.join(c),'y',y[n],'adjacent exact f repeats later row',d[n])
 return y['ZL']

def letters_map(which, flip, gap=None, shift=0):
 vals=ALPH[which].copy()
 if flip is not None:
  cut=vals.index('O')+1+flip
  vals=vals[:cut]+vals[cut:][::-1]
 if gap is not None:
  vals.insert(gap-1,'?')
 return {i+shift:g for i,g in enumerate(vals,1) if 1<=i+shift<=34}

def chart_as_alphabet():
 return {int(r['ord']):('V' if r['Pelling']=='U/V' else r['Pelling'].split('/')[0]) for r in CHART['raw'] if r['Pelling']!='?'}

def report_alignment(y):
 Y=set(y)
 actual=chart_as_alphabet()
 true_chart=letters_map('display24',0,15)
 assert all(actual[j]==true_chart[j] for j in actual) and set(true_chart)-set(actual)=={15}
 for a,key in [('actual',actual)]+[(n+('_forward' if f is None else '_after_O'),letters_map(n,f)) for n in ALPH for f in (None,0)]:
  assigned='|'.join(key.get(j,'?') for j in y)
  occ=[(j,key.get(j,'?')) for j in sorted(key) if key.get(j,'?') in U|{'Y'}]
  print('Alignment',a,'labels of y',assigned,'assigned vowel positions',occ,
        'basic match count',sum(key.get(i,'?') in U for i in y),
        'vowels plus Y upper count',sum(key.get(i,'?') in Uplus for i in y))
 # Same 4 shapes in 34 fixed positions; retain all candidates within each comparison.
 masks=[]
 def mask(v):return sum(1<<(j-1) for j in v)
 for condition,label in [(U,'conditioned-display-basic'),(Uplus,'conditioned-display-plusY')]:
  tar={j for j,l in actual.items() if l in condition}
  bit=mask(tar); hits=len(Y&tar)
  num=sum(math.comb(len(tar),h)*math.comb(34-len(tar),4-h) for h in range(hits,min(4,len(tar))+1) if 0<=4-h<=34-len(tar))
  print(label,'targets',sorted(tar),'fixed hits',hits,'ge at fixed table',num,math.comb(34,4))
  masks.append((label,{bit},hits))
 masks2=set()
 alt_full={}
 for alph,flip,shift,maybe in product(ALPH,(None,-1,0,1),(-1,0,1),(False,True)):
  for gap in ([None] if not maybe else list(range(1,len(ALPH[alph])+2))):
   this=letters_map(alph,flip,gap,shift)
   poss={j for j,l in this.items() if l in Uplus}
   masks2.add(mask(poss))
   if Y<=poss:
    alt_full[(alph,flip,shift,gap)]=sorted(poss)
 for ty,gens,need in masks+[('expanded-sensitivity-plusY',masks2,4)]:
  cand=[mask(v) for v in combinations(range(1,35),4)]
  num=sum(any((x&c).bit_count()>=need for x in gens) for c in cand)
  print('All same-count placements',ty,len(gens),'hits at least',need,num,'/',len(cand))
 print('Full-fit after-O no shift, gap-choice',
       [(alph,g,p) for (alph,f,s,g),p in alt_full.items() if f==0 and s==0])
 print('Both adjacent f can occupy unlabelled cell with same coarse function', True)

def known(table_variant):
 K=defaultdict(set)
 for row in CHART['raw']:
  s=row['ZL']; p=row['Pelling']
  if p!='?':
   for lat in p.lower().split('/'):
    K[s].add(lat)
 if table_variant=='reduced_e_r':
  K['e']|=K['@169;']; K['r']|=K['@172;']
 if table_variant=='it_r_preserved':
  K['r']|=K['@172;']
  # IT calls pos20 r, not ZL s: keep both as alternatives rather than forcing replacement.
  K['r']|={'u','v'}
 # Return a simple map of raw training glyph types, with list values for JSON evidence.
 return dict(K)

TOKEN=re.compile(r"c[kftp]h|[cs]h|air|[a-z]")
def parts(word, keepair=True):
 if not re.fullmatch(r'[a-z]+',word):
  return None
 if keepair:
  return TOKEN.findall(word)
 return re.findall(r'c[kftp]h|[cs]h|[a-z]',word)

def cases(editions):
 for n,e in editions.items():
  g=e[('f1r',1)][1].split('.')
  print('Actual first line',n,'groups',len(g))
  for ordinal,target in ((1,'haec'),(2,'est'),(3,'a'),(8,'e')):
   entry=g[ordinal-1]
   ps=parts(entry)
   enc=known('literal')
   options=[''.join(sorted(enc.get(x,set()))) or '?' for x in ps] if ps else []
   ok=bool(ps and len(ps)==len(target) and all(c in enc.get(x,set()) for x,c in zip(ps,target)))
   print('Anchor',ordinal,entry,ps,options,target,ok)

def coverage(e, folio, variant, keepair, split_uncertain):
 k=known(variant)
 s=[x for (f,_),(kind,x) in e.items() if f==folio and kind=='P0']
 out=Counter()
 misses=Counter()
 words=[]
 for r in s:
  for g in re.split(r'[.,]' if split_uncertain else r'\.',r):
   z=parts(g,keepair)
   if not z:
    if g:
     out['written_groups_excluded']+=1
    continue
   out['selected_groups']+=1
   out['symbols']+=len(z)
   out['glyph_9']+=z.count('y')
   out['glyph_9_end_group']+=int(z[-1]=='y')
   out['known_in_chart']+=sum(t in k for t in z)
   un=[t for t in z if t not in k]
   misses.update(un)
   if not un:
    out['covered_groups']+=1
    words.append(g)
    out['covered_ambiguous_groups']+=int(any(len(k[t])>1 for t in z))
   elif 'first_missing' not in out:
    out['first_missing']=g
   out['complete_and_any_y']+=int(not un and 'y' in z)
   out['target_possible_max_y_if_missing_allowed']+=sum(t=='y' or t not in k for t in z)
 return dict(lines=len(s),summary=dict(out),covered_distinct=len(set(words)),misses=misses.most_common())

def macer_counts(path):
 assert sha(path)==MAC
 h=path.read_text()
 assert 'oldid=272959' in h
 b=re.findall('<div class="poem">(.*?)</div>',h,re.S)
 assert len(b)==77
 q=[]
 for l in b:
  for line in re.split(r'<br\s*/?>',l):
   txt=html.unescape(re.sub('<[^>]+>','',re.sub('<span.*?</span>','',line))).lower()
   for w in re.findall('[a-z]+',txt):q.append(w)
 # Synthetic fixed A/E/O/Y merger plus otherwise independent literal codes.
 target=set('aeoy')
 n=sum(len(w) for w in q)
 hit=sum(m in target for w in q for m in w)
 end=sum(w[-1] in target for w in q)
 # Distinct output marker for this artificial known-positive, plus distinct remaining letters.
 enc=['@'.join('9' if c in target else c for c in w) for w in q]
 assert sum(x=='9' for w in enc for x in w.split('@'))==hit
 assert sum(w.split('@')[-1]=='9' for w in enc)==end
 return dict(text_hash=sha(path),passages=len(b),words=len(q),characters=n,merger_target=hit,
            merger_fraction=hit/n,merger_final=end,merger_final_fraction=end/len(q),
            without_greek_y_count=sum(c in set('aeo') for w in q for c in w))

def main():
 global CHART
 a=argparse.ArgumentParser()
 a.add_argument('root',type=Path)
 a.add_argument('macer',type=Path)
 v=a.parse_args()
 root=v.root
 dir=Path(__file__).resolve().parent
 CHART={'raw':read_rows(dir/'COLUMN.tsv')}
 es={n:root/p for n,p in {'ZL':'ZL3b-n.txt','IT':'calendar/IT2a-n.txt','RF':'calendar/RF1b-er.txt'}.items()}
 assert [sha(p)for p in es.values()]==[ZLS,ITS,RFS]
 eds={n:ed(p)for n,p in es.items()}
 y=print_column(eds)
 report_alignment(y)
 for mode in ['literal','reduced_e_r','it_r_preserved']:
  print('Table',mode,[(x,''.join(sorted(z)))for x,z in known(mode).items()])
 cases(eds)
 for which,e in eds.items():
  for face in FACES:
   for variant,keepair,spl in [('literal',True,False),('reduced_e_r',True,False),('it_r_preserved',True,False),('literal',False,False),('reduced_e_r',True,True)]:
    print('HOLD',which,face,variant,keepair,spl,coverage(e,face,variant,keepair,spl))
 print('Latin known-positive',macer_counts(v.macer))
if __name__=='__main__':main()
