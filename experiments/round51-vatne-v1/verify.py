"""Separate implementation: forward sum DP, whole-pattern regex, literal source and positive probes."""
from transfer import *
from external import inverse
from parallel import english,sourcegroups,lattice,mklex
import math,subprocess

def optq(s,word,k):
 # Topological DP; count paths and union of projections over accepting paths only.
 n=len(s);z=len(word);matrix=[{} for i in range(n+1)]
 matrix[0][0]=[1,set()]
 for i in range(n):
  for j,(cnt,prev) in matrix[i].items():
   for a,opts in k.items():
    if not s.startswith(a,i):continue
    for v in opts:
     if not word.startswith(v,j):continue
     rec=matrix[i+len(a)].setdefault(j+len(v),[0,set()])
     rec[0]+=cnt;rec[1]|=prev
     if a in ('p','cph','cth','ckh'):rec[1].add((str(i+1)+'_'+a,v))
 cnt,vals=matrix[n].get(z,(0,set()));q=defaultdict(list)
 for k,v in sorted(vals):q[k].append(v)
 return dict(paths=cnt,values=dict(q))
def prove_text(doc):
 x=subprocess.check_output(['pdftotext','-f','44','-l','44','-layout',str(pdfpath),'-']).decode('utf-8').splitlines()
 z=[(clean(x[i]),clean(x[i+1]))for i in range(2,28,5)]
 assert len(z)==6
 h=digest(''.join(u+'\t'+v+'\n'for u,v in z))
 assert h=='e8f62f6359bfe671a7c40e395d609dc67bda819db45cdde8f31e26cf76ae6584'
 assert z==[(clean(a),clean(b))for a,b in source_44(doc)]
 tot=''.join(a.lower() for a,b in z)
 tr=''.join(b for a,b in z)
 pg=load('paragraph.json')
 for ed in ['print',*edits]:
  if ed=='print':s=tot
  else:
   xs=[l.split('>',1)[1]for l in edits[ed].read_text('latin1').splitlines() if re.match(r'^<f9v\.[1-4],[^>]*P0>',l)]
   assert len(xs)==4
   s=re.sub('[^a-z]','',''.join(xs));assert len(s)==176
  for k,post in [('literal','p23'),('roman','roman'),('sk','consonants')]:
   a=optq(s,tr if k=='literal'else (tr.lower() if k=='roman' else sk(tr)),modes[k])
   assert a==pg['editions'][ed][post],(ed,k)
 assert pg['editions']['RF']['roman']['paths']==1
 assert pg['editions']['RF']['consonants']['paths']==2048
 for k in ['roman','consonants']:
  tt=pg['editions']['RF'][k]['values']
  assert [tt[str(i)+'_p']for i in [8,15,28,32]]==[['p'],['p'],['b'],['b']]
  assert tt['86_cph']==['bl']
 return h

def matcheach(s,key,free):
 # Enumerate all source atomizations, then encode each as a regex. String has spaces
 # around every target word; an impossible # token marks a forbidden manuscript break.
 @lru_cache(None)
 def words(x):
  if not x:return [()]
  return [(k,)+other for k in key if x.startswith(k) for other in words(x[len(k):])]
 sep=' ?' if free else ''
 table={k:'(?:'+'|'.join(map(re.escape,v))+')'for k,v in key.items()}
 choices=[sep.join(table[k]for k in chain)for chain in words(s)]
 return '(?:'+'|'.join(choices)+')' if choices else '(?!)'

def realtests():
 q=load('parallel.json');out={}
 groups={k:{g for n,p in sourcegroups(k)for g in p} for k in edits}
 pairs={k:{pair for n,p in sourcegroups(k) for pair in zip(p,p[1:])}for k in edits}
 groups['union']=set().union(*groups.values());pairs['union']=set().union(*pairs.values())
 for mode in ['line','page']:
  w,l=english(mode)
  a=q[mode]['repeat'];occur={i for i in range(len(w)-2)if digest(' '.join(w[i:i+3]))==a[2]}
  assert len(occur)==a[3]
  indices=[min(i for i in occur if list(l[i])==ll) for ll in a[:2]]
  ref=tuple(w[indices[0]:indices[0]+3])
  inv=[inverse(z,'ij')for z in ref];assert all(n for n,keys in inv)
  x=[''.join(keys)for n,keys in inv]
  # Re-encode for the control only, from a fixed and observed source trigram.
  ed=lattice(w,mklex(w,'ij'))
  def pos(seq):
   r=[ed(u,False)[2]for u in seq]
   return {i for i in r[0] if i+1 in r[1] and i+2 in r[2]}
  assert occur <= pos(x) and not (pos(x[::-1]) & occur)
  out[mode]={'inversePaths':[n for n,v in inv],'occurrences':len(occur),'positive':len(pos(x)&occur),'negativeReversed':len(pos(x[::-1])&occur),'orderedTotalLL':len(pos(x))}
  string=' '+' '.join(u or '#'for u in w)+' '
  for tag in ('fold','ij'):
   for free in (0,1):
    pt={g:matcheach(g,modes[tag],free)for g in groups['union']}
    res={}
    valid={g for g in pt if re.search(' '+pt[g]+' ',string)}
    # Adjacent compounds must still occupy adjacent whole word intervals.
    hits={(a,b)for a,b in pairs['union']if re.search(' '+pt[a]+' '+pt[b]+' ',string)}
    for e in groups:
     ans=[len(valid&groups[e]),len(groups[e]),len(hits&pairs[e]),len(pairs[e])]
     if e!='union':
      v=q[mode][f'{tag}_{e}_{free}']
      assert ans[1]==v['unique']and ans[2]==0 and v['span']==int(ans[0]>0)
      if not free:assert ans[0]==v['possible']
     res[e]=ans
    out[mode][f'{tag}_{free}']=res
 return out
def herb(doc):
 a=load('outside.json')
 assert len(a['aliases'])==12 and not a['matches']
 poss=[['2v',67,'cheopchor'],['5r',77,'shody'],['9v',95,'fochor']]
 t={}
 for f,pg,z in poss:
  g=first_table(doc[pg-1]);assert code(g['cipher'])==z
  chars=set()
  for raw in [z]+a['positions'][f]:
   for k,v in modes['sk'].items():
    if k in raw:chars.update(''.join(v))
  names=[key for key,u in a['aliases'].items()if u['face']==f]
  required=[set(sk(n))-chars for n in names]
  assert all(required),(f,required)
  # P.95 and p.77 are the two non-parenthetical first Middle English examples compared.
  opts=[LL[k]for k in greedy(z)];forms={''.join(x)for x in itertools.product(*opts)}
  report={'unionConsonants':sorted(chars),'forcedMissing':sorted(set.intersection(*required)),'candidateCount':len(names),'LLpaths':math.prod(map(len,opts)),'LLtypes':len(forms)}
  if f in ['5r','9v']:
   ex=next(w for x,y,fn,w in fields(doc[pg-1])if 270<x<382 and abs(y-g['ay'])<=2)
   assert latin(ex)=={'5r':'rade','9v':'violwr'}[f]
   report['laterLL']=latin(ex)in forms
   report['spellingPaths']=sum(''.join(x)==latin(ex)for x in itertools.product(*opts))
   assert report['laterLL']
  t[f]=report
 return t
if __name__=='__main__':
 validate()
 doc=fitz.open(pdfpath)
 answer={'popplerAndPyMuPDF':prove_text(doc),'herb':herb(doc),'positiveAndRegex':realtests()}
 save('verify.json',answer)
 print(answer)
