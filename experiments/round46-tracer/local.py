"""Short local counterexamples, historic text deltas, and independent shape ballots."""
from markers import *
from codebook import extract
from diagnostic import fixed
import difflib
def diagnose():
 r=json.load(open('diagnostic.json'))['ZL11']['loci']
 changed={}
 for tag,hits in r.items():
  if hits:continue
  f,j=tag.split('#');words=cards[f][int(j)-1][0]
  src=next(t for t in rawrows('ZL')if t['face']==f and t['kind']=='P0' and t['n']==int(j))
  old=fixed(src['raw'],'11')
  changed[tag]=dict(L=src['locus'],edits=[(op,old[a:b],words[c:d])for op,a,b,c,d in difflib.SequenceMatcher(None,old,words,autojunk=False).get_opcodes()if op!='equal'])
 assert set(changed)=={'f26r#3','f26r#4','f26r#5','f33r#4'}
 return changed
def anchors():
 modes=('literal','source','keep_codes','attached','no_picture_join','brace_contents')
 out={}
 for f,i,L in [('f100r',1,'f100r.12'),('f26r',2,'f26r.2')]:
  v=cards[f][i-1][0];scores={}
  for k in files:
   raw=next(r['raw']for r in rawrows(k)if r['locus']==L)
   scores[k]={q:edit(v,normalize(raw,q))for q in modes}
  out[L]=scores
 return out
def examples():
 hl={'f1r#6':('f1r.8',5),'f10r#3':('f10r.3',5),'f13r#1':('f13r.1',1),'f107r#4':('f107r.8',1)}
 x={}
 for t,(L,j)in hl.items():
  layers=[]
  for grouped in [False,True]:
   a,k=extract(grouped,True)
   v,d=a[t]
   assert len(v)==len(d)
   layers.append((v[j-1],d[j-1]))
  assert layers[0]==layers[1]
  vers={}
  for k in files:
   s=next(r['raw']for r in rawrows(k)if r['locus']==L)
   words=linewords(s)
   vers[k]=dict(first=words[0],matching=[i for i,w in enumerate(words,1) if w==v[j-1]],para=s.startswith('<%>'))
  x[t]=dict(source=L,word=j,output=layers[0],sources=vers)
 return x
def ratings():
 a=json.load(open('photo.json'))['crops']
 ratings={'source':'??ooaaaaao?a','structure':'??ooaaaaao?a'};out={}
 for label,v in ratings.items():
  assert len(v)==12
  c=Counter();m={}
  for (f,k,i,x,y,ref),digit in zip(a,v):
   if ref=='target':m[f]=digit
   else:c['abstain' if digit=='?'else('same' if digit==ref else 'different')]+=1
  out[label]=dict(ballot=v,agreement=c,targets=m)
 return out
def scope():
 s=demo.read_text().splitlines()
 all_stars=[(i+1,w.count('</span><span'))for i,w in enumerate(s)if w.startswith('<div class="dec"')and w.count('</span><span')]
 assert sum(n for i,n in all_stars)==30
 codes=json.load(open('codes.json'))
 return dict(uncolored_line=[i+1 for i,s in enumerate(s)if '[SOURCE]'in s],bad_quote=[i+1 for i,s in enumerate(s)if 'class="subj}>'in s],adjacent=all_stars,
   role_results={q:dict(rows=x['rows'],aligned={k:y for k,y in x['fit'].items()if k!='conflicts'},transfer=x['transfer']['counts'],joint=x['transfer']['joint_on_passers'],printed=x['key'])for q,x in codes.items()if q!='toy'})
if __name__=='__main__':
 v=dict(anchor_edits=anchors(),retrospective_differences=diagnose(),pairs=examples(),second_symbol=ratings(),coding_scope=scope())
 print(v['pairs']);print(v['second_symbol'])
 dump('local.json',v)

