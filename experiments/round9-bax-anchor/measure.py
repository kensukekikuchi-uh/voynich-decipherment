"""Reproduce Bax's figure; exact surface test only, no modern species substitution."""
from pathlib import Path
from collections import Counter,defaultdict
import sys, re,json,hashlib
D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'round5-face-repeat'));import triples as tr
assert hashlib.sha256((D/'START').read_bytes()).hexdigest()=='9002a8ae6265f5f2127ddfc14587c723ad821d165817900b2aeac6c7ec440e97'
for r in (D/'START').read_text().splitlines():
 h,fn=r.split();assert hashlib.sha256((D/fn).read_bytes()).hexdigest()==h
ED=['ZL3b-n.txt','IT2a-n.txt','RF1b-e.txt','GC2a-n.txt']
TARGET=['f3v','f10v','f23r','f10r','f11r','f22v','f23v']
def herbs():
 d={}
 for l in tr.source(ED[0]).read_text('latin1').splitlines():
  m=re.match(r'^<(f\d+[rv]\d*)>\s*<! (.*)>',l)
  if m:
   tags=dict(re.findall(r'\$(\w)=([^ >]+)',m[2]))
   d[m[1]]=tags.get('I')=='H'and tags.get('H')=='1'
 assert all(pg in d for pg in TARGET)
 return {pg for pg,yes in d.items()if yes}
def read(ed,layout=True):
 rows=defaultdict(list)
 v=re.compile(r'[a-zA-Z0-9]+'if ed.startswith(('RF','GC'))else r'[a-z]+').fullmatch
 for l in tr.source(ed).read_text('latin1').splitlines():
  m=re.match(r'^<(f\d+[rv]\d*)\.(\d+),.P0>\s*(.+)$',l)
  if not m:continue
  p,n,w=m.groups();raw=re.sub(r'<![^>]*>|<%>|<\$>|<@H=[^>]*>','',w).strip()
  if layout:raw=raw.replace('<->','.')
  words=tuple(x if v(x)else None for x in raw.split('.'))
  rows[p].append((p+'.'+n,words))
 return rows
def hits(rows,pg,pair):
 return [(loc,i+1,w)for loc,words in rows.get(pg,[])for i,w in enumerate(words)if w in pair]
def page(rows,p,pair):
 if p not in rows:return dict(status='no_P0')
 loc,z=rows[p][0];return dict(first=loc,opening=z[0],opening_matches=z[0]in pair,any=hits(rows,p,pair))
def rawstats(rows,pages,pair):
 sel=[p for p in sorted(pages)if p in rows]
 ag=[q for p in sel for q in hits(rows,p,pair)]
 return dict(pages=len(sel),eligible_first_tokens=sum(rows[p][0][1][0]is not None for p in sel),eligible_tokens=sum(w is not None for p in sel for _,words in rows[p] for w in words),
  occurrences=ag,opening=[rows[p][0][0]for p in sel if rows[p][0][1][0]in pair],missing=sorted(pages-set(sel)))
def echo(rows,pages,isfirst):
 group=[(loc,w)for p in sorted(pages)for i,(loc,w) in enumerate(rows[p])if (i==0)==isfirst]
 broad=[(loc,w)for loc,w in group if w[0]and len(w[0])>=4]
 examples=defaultdict(list)
 for loc,z in broad:
  first=z[0];rest=[x for x in z[1:]if x]
  if first in rest:examples['unprefixed'].append([loc,first])
  if 'y'+first in rest:examples['prefixed_y'].append([loc,first])
  more=[w for w in rest if len(w)==1+len(first)and w[1:]==first and w[0]!='y']
  if more:examples['other_single_prefix'].append([loc,first,more])
 return dict(rows=len(group),eligible=len(broad),examples={k:examples[k]for k in ('unprefixed','prefixed_y','other_single_prefix')})
def work():
 H=herbs();assert 'f3v'in H;other=H-{'f3v'}
 o={'sample':sorted(H),'editions':{}}
 for ed in ED:
  rows=read(ed)
  pair=('hoam','9hoam')if ed.startswith('GC')else('koaiin','ykoaiin')
  opening=rows['f3v'][0][1]
  assert (opening[0],opening[5])==pair
  o['editions'][ed]=dict(source_sha256=tr.HASH[ed],targets={p:page(rows,p,pair)for p in TARGET},
    background=rawstats(rows,other,pair),ignore_layout_spans=rawstats(read(ed,False),other,pair))
 rows=read(ED[0]);o['local']={label:{'page_open':echo(rows,s,True),'other_rows':echo(rows,s,False)}for label,s in [('f3v',{'f3v'}),('background',other)]}
 return o
if __name__=='__main__':
 o=work();j=json.dumps(o,sort_keys=True,ensure_ascii=False,indent=1)+'\n'
 if '--make'in sys.argv:(D/'measure.json').write_text(j)
 else:assert j==(D/'measure.json').read_text()
 for k,a in o['editions'].items():
  print(k,[(p,r.get('opening'),len(r.get('any',[])))for p,r in a['targets'].items()]);b=a['background'];print(k,'other H1 P0',b['pages'],b['eligible_first_tokens'],b['eligible_tokens'],b['opening'],b['occurrences'][:15])
 print(o['local'])
