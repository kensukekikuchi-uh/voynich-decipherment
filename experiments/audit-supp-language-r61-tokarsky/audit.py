#!/usr/bin/env python3
"""Independent counts of R61 fixed forms, source rows, and Latin line joins."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
import json
from pathlib import Path
import re
from subprocess import check_output
from unicodedata import normalize
from xml.etree import ElementTree as ET
import zipfile

P=Path(__file__).resolve().parent
O=P.parent/'round61-tokarsky-stem-water'
WANTED=set('chtos ctos cthos cto ctho ctha cth ctol cthol cthal chtol chtal cty chty cthy'.split())
NEG=set('eotas chotas eotos chotos eatos chatos eatas chatas chtas ctas cthas chto chta cta cht ctal'.split())
ABASE={'okaral','okaran'}
AFLEX=ABASE|{'okoral','okoran'}
TOP={'cthy','cthol'}
LFORM='coles colis colem coli cole colum colium caulis caulem cauli caule caules caulium caulibus'.split()

@dataclass(frozen=True)
class Edge:
 face:str
 line:str
 tag:str
 section:str
 language:str
 hand:str
 content:str

def sha(raw):return sha256(raw).hexdigest()
def read(raw):
 sections={}
 for line in raw.decode('utf-8-sig').splitlines():
  if not line.startswith('<'):continue
  head,_,value=line[1:].partition('>')
  if not head.startswith('f'):continue
  if ',' not in head:
   sections[head]=dict(item[1:].split('=',1) for item in value.lstrip().lstrip('<!').split() if item.startswith('$') and '=' in item)
   continue
  pos, tag=head.split(',',1)
  face, local=pos.split('.',1)
  g=sections[face]
  clean={k:g.get(k,'?').rstrip('>') for k in ('I','L','H')}
  yield Edge(face,local,tag[1:],clean['I'],clean['L'],clean['H'],value.strip())

def split(line,loose):
 # Working signature: notes not tokens; marker exclusions same as prerecord.
 text=re.sub(r'<![^>]*>|<%>|<\$>','',line.content)
 text=re.sub(r'<[^>]*>','.',text)
 if loose:
  text=re.sub(r'\[([^:\[\]]+):[^\[\]]+\]',r'\1',text)
  text=re.sub(r'\{([a-z]+)\}',r'\1',text)
 br=set('.-%'+(',' if loose else ''))
 curr=''; words=[]
 for c in text:
  if c in br:
   if curr:words.append(curr)
   curr=''
  else:curr+=c
 if curr:words.append(curr)
 return words

def check_paper(file):
 # Row groups by columns of printed table, rather than decoded word forms.
 layout=check_output(['pdftotext','-layout','-f','23','-l','25',str(file),'-']).decode()
 by={}
 for line in layout.splitlines():
  items=line.split()
  where=[i for i,k in enumerate(items) if k in ('bot','astro','pharm','bio','text')]
  if len(where)!=1:continue
  k=where[0]
  if not k+2<len(items) or not re.fullmatch('[0-9]+[rv][0-9]*',items[k+1]):continue
  counts=items[k+2:]
  if any(not x.isdecimal() for x in counts):continue
  fr='f'+items[k+1]; x=list(map(int,counts))
  assert sum(x[:-1])==x[-1] and fr not in by
  by[fr]=[items[k],x[-1]]
 return by

def analyse(edges,loose,paper):
 scopes=defaultdict(lambda:defaultdict(lambda:[0,0,0,0]))
 byhand=defaultdict(lambda:[Counter(),Counter()])
 byleaf=defaultdict(lambda:[Counter(),Counter()])
 exemplar=[]
 position={'stem':[],'water_fixed':[],'water_editorial_sensitivity':[]}
 cites=['f78r.47','f66r.82','f67v2.16','f67v2.20','f116r.46','f103r.19','f107r.30','f86v6.31']
 face_counter=Counter()
 type_count=defaultdict(Counter)
 for line in edges:
  idx=f'{line.face}.{line.line}'
  ts=split(line,loose)
  if idx in cites:exemplar.append([idx,line.tag,line.content])
  for i,w in enumerate(ts,1):
   cite=[idx,line.tag,i,w,line.section,line.language,line.hand]
   valid=w.isascii() and w.islower() and w.isalpha()
   strong=w in WANTED|NEG
   other_same_prefix=w.startswith(('ct','cht')) and not strong if valid else False
   group='L' if line.tag.startswith('L') else 'P0' if line.tag=='P0' else None
   sc=('ALL',group) if group else ('ALL',)
   if not valid:
    for v in sc:scopes[v][line.section][3]+=1
    continue
   for v in sc:
    q=scopes[v][line.section]
    q[0]+=int(strong);q[1]+=1;q[2]+=int(other_same_prefix)
   if strong:
    face_counter[line.face]+=1
    if group=='L':position['stem'].append(cite)
   if w in AFLEX:
    position['water_editorial_sensitivity'].append(cite)
    if w in ABASE:position['water_fixed'].append(cite)
   if strong and group=='P0':
    type_count[line.section][w]+=1
   if group=='P0':
    side=int(line.section!='H')
    h=byhand[(line.language,line.hand)][side]; phy=re.sub(r'^(f[0-9]+)[rv][0-9]*$',r'\1',line.face);i2=byleaf[phy][side]
    for log in (h,i2):
     log.update({'all':1,'tested':int(strong),'other_same_prefix':int(other_same_prefix),'largest2':int(w in TOP)})
 mismatches={f:[g,num,face_counter[f]] for f,(g,num) in paper.items() if num!=face_counter[f]}
 out_absent={f:n for f,n in face_counter.items() if f not in paper}
 body=byhand
 H=sum((v[0] for v in body.values()),Counter())
 N=sum((v[1] for v in body.values()),Counter())
 def frac(c):return (c['tested']-c['largest2'])/c['all'] if c['all'] else None
 differences=[frac(H-s[0])-frac(N-s[1]) for f,s in byleaf.items() if frac(H-s[0]) is not None and frac(N-s[1]) is not None]
 return dict(
  summary=dict(scopes),line_examples=exemplar,
  manuscripts_positions=position,body_by_hand={'/'.join(k):v for k,v in body.items()},
  leaf_count=len(byleaf),leaves_with_both=sum(s[0]['all']>0 and s[1]['all']>0 for s in byleaf.values()),
  mixed_leaf_loci={f:s for f,s in byleaf.items() if s[0]['all'] and s[1]['all']},
  removes_two_highest_diagnostic={'H_other_pos_over_P0':[H['tested']-H['largest2'],H['all']],
     'non_H_other_pos_over_P0':[N['tested']-N['largest2'],N['all']],
     'leave_one_leaf_pp_range':[min(differences)*100,max(differences)*100]},
  distribution_diffs=mismatches,distribution_not_listed=out_absent,
  body_words=dict(type_count))

def check_history(path):
 with zipfile.ZipFile(path) as z:doc=z.read('alcorpus_0.4.0/Avic_Canon_la.xml').decode()
 def local(t):return t.tag.rsplit('}',1)[-1]
 # Mark word-internal line breaks at the XML-element level; everything else becomes a boundary.
 MARK='\ufffb'
 def emit(e):
  k=local(e)
  if k in ('note','sic'):return ''
  if k=='choice':
   return emit(next(z for z in e if local(z)=='corr'))
  if k=='lb':
   return MARK if e.get('break')=='no' else ' '
  s=(e.text or '')+''.join(emit(x)+(x.tail or '') for x in e)
  return (' '+s+' ') if k in ('p','head') else s
 def counts(data):
  root=ET.fromstring(data)
  docs=[e for e in root.iter() if local(e)=='div' and e.get('type')=='liber']
  texts=[re.sub(r'\s*'+MARK+r'\s*','',emit(bk)) for bk in docs]
  hits=[Counter(re.findall(r'[^\W\d_]+',normalize('NFKC',t).casefold())) for t in texts]
  rawtotal=sum(hits,Counter())
  return dict(total=sum(rawtotal.values()), totals_per_book=[sum(x.values()) for x in hits],requested={w:rawtotal[w] for w in LFORM})
 # For the independent match use tokens on either side of bare inline <lb/>. A paragraph/text tag isn't a permitted join.
 hyph_pattern=re.compile(r'([^\W_\d])-\s*(<lb\b[^>]*?/>)\s*([^\W_\d])')
 def remove_line_hyph(s):return hyph_pattern.sub(lambda m:m[1]+m[3],s)
 original=counts(doc);joined=counts(remove_line_hyph(doc))
 # Raw colum at line end is kept in XML so the editor's token can be identified precisely.
 follow=[]
 rx=re.compile(r'(?<![A-Za-z])colum-\s*<lb\b[^>]*?/>\s*([a-z]+)',re.I)
 for m in rx.finditer(doc):
  pages=re.findall(r'<pb\s+n="([^"]+)"',doc[:m.start()])
  follow.append([pages[-1] if pages else None,doc.count('\n',0,m.start())+1,'colum'+m[1]])
 return {'sha256_xml':sha(doc.encode()),'marked_only':original,'with_line_hyph':joined,'suspect_colum':follow}

def main():
 arg=argparse.ArgumentParser()
 manifest=json.loads((P/'inputs.json').read_text())
 for k in manifest:arg.add_argument(k,type=Path)
 A=vars(arg.parse_args())
 frozen='1992bf7f2aa9a2204bd90e1b6a388f4aaf7c1f9d81561a4367ee04d1ebd6c3ca'
 assert sha((O/'SHA256SUMS').read_bytes())==frozen
 hashes={k:sha(A[k].read_bytes()) for k in manifest}
 assert hashes=={k:r[1] for k,r in manifest.items()}
 paper=check_paper(A['paper'])
 frozen_counts=json.loads((O/'counts.json').read_text())
 assert paper==frozen_counts['published_table']
 f=Counter()
 for s,c in paper.values():f[s]+=c
 data={}
 for n in ('IT2a','ZL3b','RF1b-e'):
  data[n]={}
  for m in ('strict','first_split'):
   v=analyse(list(read(A[n].read_bytes())),m=='first_split',paper)
   baseline=frozen_counts['editions'][n][m]
   assert v['summary']==baseline['by_section'],(n,m)
   assert v['manuscripts_positions']['water_fixed']==baseline['water']
   assert v['manuscripts_positions']['stem']==[e for e in baseline['stems'] if e[1].startswith('L')]
   assert v['leaf_count']==baseline['cluster_primary_H_minus_non_H']['folio_clusters']
   assert v['distribution_not_listed']==baseline['present_faces_not_in_author_table']
   data[n][m]=v
 lat=check_history(A['latin'])
 b=json.loads((O/'latin-counts.json').read_text())
 for arm,old in [('marked_only','marked_nonbreaking_linejoin'),('with_line_hyph','also_join_visible_lineend_hyphens')]:
  s=lat[arm];t=b[old]
  assert s['total']==t['tokens_total'] and s['totals_per_book']==t['tokens_by_book']
  assert s['requested']=={k:v[-1] for k,v in t['form_counts_by_book_and_sum'].items()}
 assert lat['suspect_colum']==b['apparent_colum_folio_xml_line_joined_form']
 out=dict(parent_sha256=frozen,inputs=hashes,paper_forms_sorted=sorted(WANTED),paper_zeros_sorted=sorted(NEG),paper_folio_count=len(paper),paper_counts_by_section=f,data=data,history=lat)
 print(json.dumps(out,ensure_ascii=False,indent=1,sort_keys=True))
if __name__=='__main__':main()
