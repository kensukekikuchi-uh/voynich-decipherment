"""Lexical transfer only. No recipe instructions or therapeutic headwords are counted."""
from lxml import etree
from census import *
def csrc():
 z=etree.parse(str(C/'51A20579.xml'),etree.XMLParser(resolve_entities=False,no_network=True))
 lex=(C/'51Lexicon0149.txt').read_text()
 h=load('labels.json')
 P='{http://www.tei-c.org/ns/1.0}'
 def flat(t):return ' '.join(''.join(t.itertext()).split())
 def findno(k):return next(s for s in z.iter()if s.sourceline==k and str(s.tag).endswith('div'))
 ind={}
 for line in lex.splitlines():
  m=re.match(r"^([A-Za-z'ſ\-\s]+?)\s+(\d+)",line)
  if m:ind.setdefault(latin(m[1]),[]).append(int(m[2]))
 em={}
 for f,v in h.items():
  chapter=findno(v['chapter'])
  assert chapter.get('type')=='chapter' and chapter.find(P+'head') is not None
  assert int(chapter.xpath('preceding::t:pb[1]/@n',namespaces={'t':P[1:-1]})[0])==v['page']
  eng=findno(v['names']);assert eng.getparent()==chapter
  title=flat(chapter.find(P+'head'))
  # literal English section only. Matching index can point to another page or contain misprints.
  nameparts=re.findall(r'in Engliſh,?\s+([^:.]+)',flat(eng))
  assert nameparts
  for form in v['title']:assert form.lower() in title.lower(),(f,form,title)
  terms=[]
  for u in nameparts:
   terms.extend(re.split(r', (?:and |or )?| and | or ',u))
  assert [latin(u)for u in terms]==[latin(u)for u in v['namesEn']],(f,terms)
  for key in dict.fromkeys(map(latin,v['title']+terms)):
   em[key]={'face':f,'index':ind.get(key,[]),'title':key in map(latin,v['title']),'names':key in map(latin,terms)}
 return em
def inverse(t,m):
 # Ignore position; return count of successful paths and first witness. Not count of distinct EVA inputs.
 assert m in ('fold','ll','ij')
 text=target(t,m);d={0:(1,())}
 for i in range(len(text)):
  if i not in d:continue
  for k,vv in modes[m].items():
   for v in vv:
    if text.startswith(v,i):
     j=i+len(v);assert j>i
     if j not in d:d[j]=(0,d[i][1]+(k,))
     d[j]=(d[j][0]+d[i][0],d[j][1])
 w,example=d.get(len(text),(0,()))
 if w:
  assert fits(''.join(example),t,m),t
 return [w,example]
def check(doc):
 keys=csrc()
 groups={k:{typ:inverse(k,typ) for typ in ('fold','ll','ij')}for k in keys}
 candidates={}
 for f,num in [('2v',67),('5r',77),('9v',95)]:
  row=first_table(doc[num-1]);ff,co,err=accept(row);assert ff==f and not err
  broad=sorted({w for ed in edits for w in stream(ed,f,*co)[1] if plain(w)})
  part=sorted({w[i:j] for w in broad for i in range(len(w)) for j in range(i+1,len(w)+1)})
  candidates[f]={'author':[code(row['cipher'])],'native':broad,'substring':part}
 stats={};matches=[]
 for f,methods in candidates.items():
  stats[f]={}
  for b,words in methods.items():
   stats[f][b]={'words':len(words)}
   for m in ['fold','ll','ij','sk']:
    yes=[(x,w) for x,u in keys.items()for w in words if fits(w,x,m)]
    stats[f][b][m]={g:sum(keys[x]['face']==g for x,w in yes)for g in candidates}
    for x,w in yes:matches.append((f,b,m,keys[x]['face'],x,w))
 print('forms',len(keys),'covered index',sum(bool(v['index'])for v in keys.values()))
 print({k:(keys[k]['face'],v['fold'][0],v['ll'][0],v['ij'][0])for k,v in groups.items()})
 print('matches',len(matches),matches[:15])
 save('outside.json',dict(aliases=keys,unconstrained_inverse=groups,positions={f:g['native']for f,g in candidates.items()},counts=stats,matches=matches))
if __name__=='__main__':validate();check(fitz.open(pdfpath))
