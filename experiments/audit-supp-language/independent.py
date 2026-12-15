#!/usr/bin/env python3
"""Independent recomputation for round28-montiel, from pinned star positions and transcriptions."""
import hashlib, itertools, json, re, statistics, sys
from pathlib import Path
from collections import Counter
import xml.etree.ElementTree as E
import zipfile, unicodedata

root, mont, alc=map(Path,sys.argv[1:])
result=root/'round28-montiel'
pos=root/'round3-star-geometry'

pins=[
 (result/'SHA256SUMS','41d916ce515c10a3d70e7fca09a5aa46c136ef6b09b4d87acfdf90cdaa82442d'),
 (pos/'margins.json','7f6ab29bcdd758aedaec4e45cc9e356b6e1253ae1a39decc3467662874c4f3f6'),
 (pos/'lines.json','9494babd0998c404ee29e285b2e7f9cfeb67ccec5fedf4fba5c0010f9b068c1b'),
 (mont/'README.md','d8d23172e0ba11492de7f890f991e3c1834cf17aa87eb878727100895daba588'),
 (mont/'voynich_andalusi_decoder.XV.ipynb','0f767e590f1b6f612fb13b45cd87b171d0a6784352063b0c7e0915190dafbf3f'),
 (root/'structure/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
 (root/'ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
 (root/'structure/RF1b-e.txt','e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782'),
 (root/'calendar/RF1b-er.txt','eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2'),
 (alc,'6600b39f7264ed136659e36bccef6ffa88faef49177baaa02a17f5bf74df70f1')
]
for file,sha in pins:
 assert hashlib.sha256(file.read_bytes()).hexdigest()==sha,file
for row in (result/'SHA256SUMS').read_text().splitlines():
 sha,n=row.split(None,1)
 assert hashlib.sha256((result/n).read_bytes()).hexdigest()==sha,n

readme=(mont/'README.md').read_text()
nb=json.loads((mont/'voynich_andalusi_decoder.XV.ipynb').read_text())
src=tuple(''.join(c['source']) for c in nb['cells'])
marks=json.loads((pos/'margins.json').read_text())
geo=json.loads((pos/'lines.json').read_text())['lines']
explicit=set(re.findall(r'\bf(\d+)[rv]', readme+'\n'+'\n'.join(src)))
eligible=[p for p in geo if p[1:-1] not in explicit]
assert len(eligible)==20 and eligible==json.loads((result/'endings.json').read_text())['held']
assert {p[1:-1] for p in geo if p not in eligible}=={'107','116'}

versions={'IT':'structure/IT2a-n.txt','ZL':'ZL3b-n.txt','RF':'structure/RF1b-e.txt','RFred':'calendar/RF1b-er.txt'}
P={}; A={}; T={}
tag=re.compile(r'^<(f[^.>]+)\.(\d+)(?:[,;]([^>]+))?>\s*(.+)$')
for version,file in versions.items():
 P[version]={}; A[version]={}; T[version]=Counter()
 for line in (root/file).read_bytes().decode('latin1').splitlines():
  hit=tag.match(line)
  if not hit:continue
  p,n,role,s=hit.groups()
  if p not in geo:continue
  n=int(n)
  d=A[version].setdefault(p,{})
  assert n not in d,(version,p,n)
  s0=s
  if p in eligible:
   T[version]['all_loci_start']+=int('<%>' in s0)
   T[version]['all_loci_end']+=int('<$>' in s0)
  s=s.replace('<->','.').replace('<~>','.')
  s=re.sub(r'<[^>]*>','',s).lower()
  d[n]=s
  if role is not None and re.fullmatch(r'.P0',role):
   P[version].setdefault(p,{})[n]=('<%>' in s0,'<$>' in s0,s)
   if p in eligible:
    T[version]['P0_start']+=int('<%>' in s0)
    T[version]['P0_end']+=int('<$>' in s0)

def options(raw):
 raw=re.sub(r'@\d+;','?',raw)
 raw=raw.translate(str.maketrans('','','{}\'.,'))
 roots=[raw]
 while roots and any('[' in x for x in roots):
  new=[]
  for text in roots:
   m=re.search(r'\[([^\]\[]*)\]',text)
   new.extend([text] if m is None else [text[:m.start()]+w+text[m.end():] for w in m[1].split(':')])
  roots=new
 for text in roots:
  if not re.fullmatch(r'[a-z?]*',text):raise ValueError(text)
 return roots
goal='daiin'
suf=re.compile(r'[d?][a?][i?][i?][n?]$')
def last(words,split=False):
 if split:words=words.replace(',','.')
 return next((x for x in reversed(words.split('.')) if x),'?')
def clear(s):return re.fullmatch(r'[a-z]+',s) is not None

# Independent state machine: use actual suffix strings, not numbered transitions from endings.py.
# For an accepting match only the longest proper suffix that is also a prefix need be retained.
prefixes=[goal[:i] for i in range(len(goal))]
trans={}
for t in prefixes:
 for c in 'dainz':
  observed=t+c
  trans[t,c]=(next(x for x in reversed(prefixes) if observed.endswith(x)),int(observed.endswith(goal)))
def capacity(seq):
 L={'':0}
 for locus in seq:
  best={}
  for s in options(locus):
   trial=L
   for c in s:
    nextrow={}
    symbols='dainz' if c=='?' else (c if c in 'dain' else 'z')
    for a,old in trial.items():
     for b in symbols:
      stage,now=trans[a,b]
      current=old+now
      if current>nextrow.get(stage,-1):nextrow[stage]=current
    trial=nextrow
   for stage,current in trial.items():
    if current>best.get(stage,-1):best[stage]=current
  L=best
 return max(L.values())

def align(p,ratio):
 Y=[(row[0],row[1]) for row in geo[p] if row[1] is not None]
 dy=[b[1]-a[1] for a,b in itertools.pairwise(geo[p]) if a[1] and b[1] and b[1]>a[1]]
 med=statistics.median(dy)
 closest={}
 for sy in marks[p]:
  dx,anchor=min((abs(y-sy),n) for n,y in Y)
  if dx>med*ratio:continue
  closest[anchor]=min(dx,closest.get(anchor,float('inf')))
 return closest
def ids_match(p,ver):
 return tuple(P[ver][p])==tuple(row[0] for row in geo[p])
def bothflags(p,n,vs,i):
 return all(n in P[v][p] and P[v][p][n][i] for v in vs)

data={}
for p in eligible+['f107r']:
 data[p]={}
 for v in versions:
  a=capacity([s for _,_,s in P[v][p].values()])
  b=capacity(A[v][p].values())
  data[p][v]=(a,b)
end=json.loads((result/'endings.json').read_text())
for v,b in end['editions'].items():
 for z in b['tables']:
  assert data[z['p']][v]==(z['capacity'],z['capacity_all_loci']),(v,z['p'],data[z['p']][v])
def selected(r,vs=('ZL','IT')):
 y={}
 for p in eligible:
  if not all(ids_match(p,v) for v in versions):continue
  y[p]=tuple(n-1 for n in sorted(align(p,r)) if bothflags(p,n,vs,0) and bothflags(p,n-1,vs,1))
 sites=[(p,n) for p,L in y.items() for n in L]
 return y,sites
def hits(sites):
 out={}
 for v in versions:
  q=[((p,n),P[v][p][n][2]) for p,n in sites]
  out[v]={
   'clear':sum(clear(last(s)) for _,s in q),
   'strict':sum(last(s)==goal for _,s in q),
   'comma_split':sum(last(s,True)==goal for _,s in q),
   'comma_loci':[f'{p}.{n}' for (p,n),s in q if last(s,True)==goal],
   'soft':sum(any(suf.search(x) for x in options(s)) for _,s in q),
   'soft_locations':[f'{p}.{n}' for (p,n),s in q if any(suf.search(x) for x in options(s))],
  }
 out['cross_version']={
  'all_clear':sum(all(clear(last(P[v][p][n][2])) for v in versions) for p,n in sites),
  'any_clear':sum(any(clear(last(P[v][p][n][2])) for v in versions) for p,n in sites),
  'any_comma_split':sum(any(last(P[v][p][n][2],True)==goal for v in versions) for p,n in sites),
  'any_soft':sum(any(any(suf.search(x) for x in options(P[v][p][n][2])) for v in versions) for p,n in sites),
 }
 return out
bands=[]
for r in (.30,.45,.60,.75,.90):
 y,sites=selected(r)
 h=hits(sites)
 bands.append({'pitch':r,'sites':len(sites),'versions':h})
 if r==.60:
  loc={f'{p}.{n}' for p,n in sites}
  for v in versions:
   h0=end['editions'][v]['held']['high']
   assert h0['n']==len(sites)
   assert [h0[k] for k in ('clear','hard_end','split_end','soft_end')]==[h[v][k] for k in ('clear','strict','comma_split','soft')]
   g={f"{z['p']}.{a['n']}" for z in end['editions'][v]['tables'][:-1] for a in z['high_loci']}
   assert loc==g
y,sites=selected(.60,tuple(versions))
all_four_tags={'n':len(sites),'versions':hits(sites)}
star_counts={
 'all_stars':{p:len(marks[p]) for p in eligible},
 'closest_at_060':{p:len(align(p,.60)) for p in eligible},
 # Keep only mutually transcribed starts matched to a star, excluding P0 discordant sheets.
 # Missing sheets not scored, like the primary boundary analysis.
 'joint_start_at_060':{p:sum(bothflags(p,n,('ZL','IT'),0) for n in align(p,.60)) for p in eligible if all(ids_match(p,v) for v in versions)}
}
demand={}
for name,t in star_counts.items():
 needed={p:max(0,n-1) for p,n in t.items()}
 demand[name]={'facs':len(t),'starts':sum(t.values()),'demand':sum(needed.values()),'capacity':{v:{
  'all_loci':sum(data[p][v][1] for p in t),
  'shortfall':sum(max(0,need-data[p][v][1]) for p,need in needed.items()),
  'short_faces':sum(need>data[p][v][1] for p,need in needed.items()),
 } for v in versions}}

f106={v:tuple(P[v]['f106r']) for v in versions}
structure={'n_rows':{v:len(a) for v,a in f106.items()},
 'missing_from_it':{v:sorted(set(f106['IT'])-set(a)) for v,a in f106.items()},
 'added_to_it':{v:sorted(set(a)-set(f106['IT'])) for v,a in f106.items()}}
# Arithmetic control: avoid treating ZL/RF witness overlap as additional positions.
assert len(set().union(*(set(k) for k in f106.values())))>=max(map(len,f106.values()))
# Recompute the segmentation of native versus cross-sample edges from the JSON string literal, only.
import ast
rows=ast.literal_eval(re.search(r'evidencias_folios\s*=\s*(\[.*?\n\])',src[63],re.S)[1])
words=[r[1].split() for r in rows]
intern=Counter(e for ws in words for e in itertools.pairwise(ws))
bridges=Counter((a[-1],b[0]) for a,b in itertools.pairwise(words))
top=[w for w,n in Counter(itertools.chain.from_iterable(words)).most_common(10)]
both=intern+bridges
native_figure=(result/'matrix.txt').read_text().splitlines()
assert [(a,''.join(str(both[a,b]) for b in top)) for a in top]==[tuple(t.split()) for t in native_figure]
transition={'samples':len(words),'tokens':sum(map(len,words)),'inside':sum(intern.values()),'crossing':sum(bridges.values()),
 'daiin_within':sum(n for (a,b),n in intern.items() if a==goal),
 'daiin_crossing':sum(n for (a,b),n in bridges.items() if a==goal),
 'visible_crossing':[list(e) for e in bridges if all(a in top for a in e)],
 'visible_inside':sum(n for e,n in intern.items() if all(a in top for a in e)),
 'visible_total':sum(n for e,n in both.items() if all(a in top for a in e))}
# The local TEI comparison changes handling only at an explicit break='no' boundary.
# An application using untagged discourse boundaries would need its own protocol.
xml_results={}
with zipfile.ZipFile(alc) as Z:
 for name in ('Albucasis_Chirurgia','Avic_Canon','Abeng_SimplMed'):
  b=Z.read('alcorpus_0.4.0/'+name+'_ar.xml'); doc=E.fromstring(b)
  for el in doc.iter():el.tag=el.tag.split('}')[-1]
  pars=doc.findall('.//body//p')
  def plain(pt):
   pieces=[pt.text or '']
   for el in pt:
    if el.tag in ('lb','pb'):
     pieces.append('' if el.get('break')=='no' else ' ')
    elif el.tag not in ('note','head','milestone','add'):
     pieces.append(plain(el))
    pieces.append(el.tail or '')
   return ''.join(pieces)
  lines=[]
  for p in pars:
   text=unicodedata.normalize('NFC',plain(p))
   mask=''.join(c for c in text if c!='ـ' and not unicodedata.category(c).startswith('M'))
   t=re.findall(r'[\u0621-\u063a\u0641-\u064a\u066e-\u06d3\u06fa-\u06fc]+',mask)
   if t:lines.append(t)
  xml_results[name]={'nonempty':len(lines),'exact_mentions':sum(t.count('تمت') for t in lines),'exact_endings':sum(t[-1]=='تمت' for t in lines),
   'break_no':sum(el.tag in ('lb','pb') and el.get('break')=='no' for p in pars for el in p.iter())}
doc={'eligible':eligible,'pitch_sensitivity':bands,'same_flags_four':all_four_tags,'conditional_capacity':demand,
'f106r_flags_and_ids':structure,'tag_census':T,'markov':transition,'arabic_control':xml_results}
print(json.dumps(doc,indent=2,ensure_ascii=False))
