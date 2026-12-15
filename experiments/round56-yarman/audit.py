"""R56. Inspect data, never run publisher's code. Output: derived measures + positions only."""
from collections import Counter,defaultdict
import os, re, json, string, unicodedata as U, zipfile, itertools as it, hashlib
from pathlib import Path
import xml.etree.ElementTree as ET
import fitz
ROOT=Path(os.environ['VOY_MARG_DATA'])
def sha(b):return hashlib.sha256(b).hexdigest()
def norm(t):return U.normalize('NFKC',t)
sources=json.loads(Path('sources.json').read_text())
for f,d in sources['inputs'].items():
 assert sha((ROOT/f).read_bytes())==d['sha256'],f
z=zipfile.ZipFile(ROOT/'m56y.zip')
def src(f):return z.read(z.namelist()[0]+f)
for f,h in sources['members'].items(): assert sha(src(f))==h
README=src('README.md').decode('utf-8-sig')
css=src('evaFontCSS.css').decode('utf-8-sig')
rules=re.findall(r'^"([^"]*)", "([^"]*)"\)',css,re.M)
assert len(rules)==len(dict(rules))==116
assert all(re.escape(k)==k for k,v in rules)
tokens=dict(zip('edp','\ue001\ue002\ue003'))
readings={'e':('ITH','IS'),'d':('EY','E'),'p':('SOU','SON')}
options={tokens[k]:v for k,v in readings.items()}
assert all(norm(dict(rules)[k]).upper()==v[0] for k,v in readings.items())
trans=str.maketrans(string.ascii_lowercase,string.ascii_uppercase,'., \t\r\n')
def apply(s,variable=False):
 # literal replacements, in the order from the inside out. No folding math letters before the LAST step.
 for k,v in rules:s=s.replace(k,tokens.get(k,v) if variable else v)
 return norm(s)
def visible(x):
 return '' if x.tag=='comment' else (x.text or '')+''.join(visible(y)+(y.tail or '') for y in x)
def form(x,which='display'):
 # match the XPath input; also enumerate each choice as an alternative, never concat alternatives
 parts=[[x.text or '']]
 for y in x:
  a=[visible(q) for q in y if q.tag=='unclearAlt'] if y.tag=='choice' else [visible(y)]
  assert a
  if y.tag=='choice':
   if which=='display':a=['⟦'+' / '.join(a)+'⟧']
   elif which=='none':a=['⟦⟧']
  parts.append([v+(y.tail or '') for v in a])
 return [''.join(p) for p in it.product(*parts)]
def rows(fn):
 return [((f.get('surfaceN') or f.get('surfaceNros'))+'.'+(x.get('lineN') or x.get('lineNros')),x) for f in ET.fromstring(src(fn)).iter('surface') for x in f.iter('line')]
PDF=['ZL3b-n.pdf','ZL3b-n_updated.pdf','Herbal.pdf']
XML=['ZL3b-n.xml','ZL3b-n_updated.xml','herbal.xml']
def overlapping(s,q):return len(re.findall('(?='+re.escape(q)+')',s))
def counts(s):
 return {q:overlapping(s,q) for q in ['IHΣ','IΣ','THEOU','THEOS','YIOS','YIOU','KYRIE']}
report={}
metrics={}
for pdf,xml in zip(PDF,XML):
 a=rows(xml)
 with fitz.open(stream=src(pdf),filetype='pdf') as t:
  p=norm('\n'.join(pg.get_text() for pg in t))
 display=[form(x)[0] for name,x in a]
 metrics[pdf]=dict(PDF_counts=counts(p),XML_count=len(a),XML_render_case_sensitive=counts('\n'.join(map(apply,display))),
  no_choice_KYRIE=sum(overlapping(apply(form(x,'none')[0]),'KYRIE') for _,x in a),
  ONLY_change_132_to_quotedblbase_KYRIE=sum(overlapping(apply(v.replace('@132;','„')),'KYRIE') for v in display),
  ONLY_change_quotedblbase_to_132_KYRIE=sum(overlapping(apply(v.replace('„','@132;')),'KYRIE') for v in display),
  choice_nodes=sum(len(list(x.iter('choice'))) for _,x in a),KYRIE_sources=[name for name,x in a if 'KYRIE' in apply(form(x)[0])])
report['metrics']=metrics
old=rows(XML[0]);new=rows(XML[1])
assert [n for n,_ in new]==[n for n,_ in old]
def ivtff(fn):
 d=defaultdict(list)
 for row in (ROOT/fn).read_text(encoding='latin1').splitlines():
  m=re.match(r'^<([^,>]+),([^>]+)>\s+(.*)',row)
  if m:d[m[1]].append((m[2],m[3]))
 return d
editions={k:ivtff(v) for k,v in [('ZL','m47fixzl.txt'),('RF','RF1b-e.txt'),('IT','IT2a-n.txt'),('VT','VT0e-n.txt')]}
def cp(s):return re.sub(r'@(\d+);',lambda m:bytes([int(m[1])]).decode('cp1252'),s)
def margin(n,x):return n.startswith('f49v.') and '#L0' in x.get('rendition','').split()
L=[(n,form(x)[0]) for n,x in new if margin(n,x)]
assert [n for n,_ in L]==[f'f49v.{i}' for i in range(1,52,2)]
M=''.join(x for n,x in L)
tab=re.findall(r'^(.?) +-> (\S+)',README,re.M)
assert len(tab)==26 and M==''.join(k for k,v in tab)
Z=''.join(cp(editions['ZL'][n][0][1]) for n,x in L)
assert Z==M
T=[apply(x) for x in M]
assert T==[norm(v) for k,v in tab]
basic=''.join(T).upper()
target=re.sub(r'[^A-ZΣ]','',re.search("IHΣ, IESIOIS[^\x60]+",README)[0])
sub={5:'IS',13:'IS',20:'IS',22:'E',9:'SON',16:'SON'}
one=''.join(sub.get(i,v.upper()) for i,v in enumerate(T,1))
assert one==target
idx=[i for i,k in enumerate(M,1) if k in readings]
trials=[(''.join(p),p) for p in it.product(*[readings.get(k,[v.upper()]) for k,v in zip(M,T)])]
global_trials=[s for s,p in trials if all(len({v for k,v in zip(M,p) if k==w})==1 for w in readings)]
queries=['KYRIEELEISON','KYRIIOISELEISON','ELEISON','KYRIEELEHSON']
report['marginal']=dict(letters=M,marks=len(M),base_length=len(basic),literal_exact=basic==target,
 edited_length=len(one),edited_exact=one==target,variant_positions=idx,changed_positions=list(sorted(sub)),
 trials=len(trials),distinct=len(set(s for s,p in trials)),exact_local=sum(s==target for s,p in trials),
 trials_uniform=len(global_trials),exact_uniform=global_trials.count(target),
 diagnostics={q:dict(base=overlapping(basic,q),example=overlapping(one,q),variants_matching=sum(q in s for s,p in trials)) for q in queries+['KYRIIOIS']})
places={}
for (name,x),(nold,ox) in zip(new,old):
 raw=form(x)[0]
 if '„' not in raw:continue
 assert '@132;' in form(ox)[0] and raw.count('„')==1
 lig=[visible(y) for y in x if y.tag=='ligature' and '„' in visible(y)]
 assert len(lig)==1 and x.find('milestone-start') is not None
 assert not any('„' in visible(y) for y in x.iter('choice'))
 details={}
 for k,d in editions.items():
  rr=[t for t in d[name] if t[0].endswith('P0')]
  assert len(rr)==1,(k,name,rr)
  code=rr[0][1]
  details[k]=dict(IDs=re.findall(r'@(132|133|196|216|168);',code))
 places[name]=dict(at_raw_start=raw.startswith('c„'),ligature=lig[0],lig_output=apply(lig[0]),transcripts=details)
report['regions']=places
ID132={k:sorted(n for n,l in d.items() if any('@132;' in v for fmt,v in l)) for k,d in editions.items()}
report['all_132']=ID132
assert sorted(places)==ID132['ZL']
report['off_list_RF']=sorted(set(ID132['RF'])-set(ID132['ZL']))
report['sample_key_labels']={str(k):norm(dict(rules)[cp('@%d;'%k)]) for k in [132,133,168,196,216]}
report['RF_only_location_8v1']={k:re.findall(r'@(132|133|196|216|168);',d['f8v.1'][0][1]) for k,d in editions.items()}
report['rule_L']={k:norm(v).upper() for k,v in rules if 'L' in norm(v).upper()}
# variable matcher. Allow a match to start OR end inside any output fragment.
# State k: some legal prior path ends with query[:k]. Maintain all matching suffixes.
def can_match(s,q):
 states={0}
 for token in s:
  nxt={0}
  for word in options.get(token,(token,)):
   st=states
   for ch in word:
    st={0}|{i+1 for i in st if q[i]==ch}
    if len(q) in st:return True
   nxt.update(st)
  states=nxt
 return False
assert all(can_match(''.join(apply(v,True) for v in M).translate(trans),q)==any(q in s for s,p in trials) for q in queries)
def transfer(a):
 found={q:dict(fixed=[],free=[]) for q in queries}
 n=0;alts=0;maxn=0;part=[];prefix=defaultdict(list)
 for ix,(name,x) in enumerate(a,1):
  if margin(name,x):continue
  n+=1
  paths=set(form(x,'branches'))
  alts+=len(paths);maxn=max(maxn,len(paths))
  out={apply(p,True).translate(trans) for p in paths}
  fixed={''.join(options.get(c,[c])[0] for c in s) for s in out}
  assert fixed=={apply(p).translate(trans) for p in paths}
  for pre in ['EL','ELE','ELEI']:
   if any(can_match(v,pre) for v in out):prefix[pre].append((ix,name))
  for q in queries:
   for k,b in [('fixed',any(q in v for v in fixed)),('free',any(can_match(v,q) for v in out))]:
    if b:found[q][k].append((ix,name))
  if any('KYRIE' in v for v in fixed):part.append((ix,name))
 return dict(eligible_line_elements=n,input_paths=alts,max_paths=maxn,hits=found,possible_prefix=prefix,casefolded_single_KYRIE=part)
report['transfer']=transfer(new)
report['external']=dict(
 Bezae_folia=[json.loads((ROOT/'m56biiif.json').read_text())['sequences'][0]['canvases'][j]['label'] for j in [97,98]],
 TEI_abbrev='P56vC1L17-05' in (ROOT/'m56be.xml').read_text() and 'κε</hi></abbr></w><w n="8">ελεησον' in (ROOT/'m56be.xml').read_text(),
 Walters_incipit='Kyrieleyson' in (ROOT/'m56wmeta').read_text())
print(json.dumps(report,ensure_ascii=False,indent=2))

