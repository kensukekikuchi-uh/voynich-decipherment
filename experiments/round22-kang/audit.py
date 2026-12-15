"""Kang: written example source audit and demonstration behavior. No third-party code run."""
import re,itertools,hashlib,json,os,csv,sys
from pathlib import Path
from collections import Counter
R=Path(os.environ.get('VM_ROOT',Path(__file__).resolve().parent.parent))
sys.path.insert(0,str(R/'round20-bhati'))
import locations as iv
DATA=Path(os.environ.get("VM_KANG","../kraw"))
COMMIT="eb35478089cfd4b74d83faa886fde5d6109574de"
Q='qokeedy chedy qokaiin ol daiin'.split()
P=['Noun','Noun','Function','Preposition','Verb']
M=['plant','energy','linker particle','with','transform']
sha=lambda b:hashlib.sha256(b).hexdigest()
def artifact():
 f=DATA/'paper'
 g=DATA/'translator'
 src=next(f.glob('*.tex')).read_text()
 assert "taken from folio f84v" in src and '\\texttt{'+' '.join(Q)+'}' in src
 assert 'simulated meaning for' in (g/'run_examples.py').read_text()
 def read(p):return list(csv.DictReader(p.open(encoding='utf8')))
 tests=[read(next(f.glob('Voynich_TestSet%d*.csv'%n)))for n in (1,2,3)]
 W=read(next(f.glob('Voynich_Grammar*.csv')))
 L=json.loads((g/'voynich_lexicon_expanded.json').read_text())
 def dec(w):
  d=L.get(w)
  return [d.get('pos','Unknown'),d.get('meaning','')]if isinstance(d,dict) else ['Unknown','❓ '+w]
 def reverse(m):
  return next((k for k,r in L.items() if isinstance(r,dict)and r.get('meaning')==m),None)
 def do(q):
  return [[w]+dec(re.sub(r'[.!,-]','',w))for w in q]
 tr=do(Q)
 def demo(k):return 'simulated meaning for '+k
 assert all(v['meaning']==demo(k) for k,v in L.items())
 assert all(v['Meaning']==demo(v['EVA Word'])for v in W)
 assert {v['EVA Word']for v in W}==set(L)
 ev1=[(r['Test ID'],dec(r['Voynich Word'])[1]==r['Expected Answer'])for r in tests[0]]
 ev2=[(r['Test ID'],do(r['Voynich Sentence'].split()))for r in tests[1]]
 ev3=[(r['Test ID'],reverse(r['English Prompt']))for r in tests[2]]
 alt={r['Test ID']:r['Voynich Sentence'].split()for r in tests[1]}
 alt.update({r['Test ID']:r['Expected Voynich Structure'].split()for r in tests[2]})
 alt.update({'synthetic%d'%(i+1):v.split()for i,v in enumerate(re.findall(r'\(Generated EVA\):\}\s*\\texttt\{([^}]+)\}',src))})
 assert len(alt)==6
 data={'commit':COMMIT,'csv_records':len(W),'types':len(L),'all_simulated':True,
  'noninjectivity_if_payload_hidden':(len(L),1),'exact_round_trips':sum(reverse(dec(w)[1])==w for w in L),
  'single_example':tr,'part_of_speech_matches':sum(a[1]==v for a,v in zip(tr,P)),'target_gloss_matches':sum(a[2]==v for a,v in zip(tr,M)),
  'CSV_sizes':list(map(len,tests)),'test1_exact_text':ev1,'test2_demonstration':ev2,'test3_lookup_prompt_as_single_value':ev3}
 return data,alt
def edit(q,D):
 # Exact semiglobal Levenshtein over all bracket paths. Equal-cost paths
 # at a row end with same consumed prefix have identical future costs.
 n=len(q);F=[(i,'','D'*i,()) for i in range(n+1)];best=F[n]
 def add(a,op,k,c=''):
  cost,w,steps,rows=a; k1=rows+((k,)if c and (not rows or rows[-1]!=k)else ())
  return (cost+int(op in 'DIS'),w+c,steps+op,k1)
 for k,s in D.items():
  U=[]
  for v in iv.variants(s):
   f=F[:]
   for c in v:
    if c in '.,':continue
    r=[(0,'','',())]
    for i,t in enumerate(q,1):
     r.append(min(add(r[-1],'D',k),add(f[i],'I',k,c),add(f[i-1],'='if c==t else '?'if c=='?'else'S',k,c)))
    f=r;best=min(best,f[n])
   U.append(f)
  F=list(map(min,zip(*U)))
 return best
def unit():
 def lev(a,b):
  if not a:return len(b)
  if not b:return len(a)
  return min(lev(a[1:],b)+1,lev(a,b[1:])+1,lev(a[1:],b[1:])+(a[0]!=b[0]and b[0]!='?'))
 for d in [{'r1':'b[a:bb]','r2':'?a'}, {'r1':'a[ab:?]b'}, {'r1':'a[ba:b]','r2':'[a:b]'}]:
  for n in range(1,4):
   for word in itertools.product('ab',repeat=n):
    q=''.join(word)
    want=min(lev(q,s[i:j]) for zz in itertools.product(*(iv.variants(v)for v in d.values())) for s in [''.join(zz)]for i in range(len(s)+1)for j in range(i,len(s)+1))
    assert edit(q,d)[0]==want
 assert edit('abcd',{'r1':'xxa.b','r2':'[q:c]d???'})[0]==0
def positive():
 D=iv.sample('ZL')['f84v']
 for k,v in D.items():
  m=re.search(r'(?:(?<=\.)|^)([a-z]+(?:\.[a-z]+){4})(?=\.|$)',v)
  if m:return (k,m[1].split('.'))
def exact(q,D,join):
 n=len(q);terms=iv.words(D,join)
 best=n+1;where=[];hits=[];ordinary=0
 for i in range(len(terms)-n+1):
  win=terms[i:i+n];w=[s for k,j,s in win]
  start=win[0][:2];end=win[-1][:2]
  if start[0]==end[0]:ordinary+=1
  diff=sum(x!=y for x,y in zip(w,q))
  if diff<best:best=diff;where=[]
  if diff==best:where.append([start,end,w])
  if not diff:hits.append([start,end])
 return {'windows':max(0,len(terms)-n+1),'same_row_windows':ordinary,'exact':hits,'min_changed':best,'where_n':len(where),'example':where[:2]}
def sample(ed,others):
 D=iv.sample(ed);N=D['f84v']
 qs={'cited':Q,**others}
 for i in range(len(Q)):
  for j in range(i+1,len(Q)+1):
   if j-i<len(Q):qs['%d-%d'%(i+1,j)]=Q[i:j]
 perm={''.join(p)for p in itertools.permutations(Q)}
 assert len(perm)==120
 A=iv.multimask(perm|{''.join(p)for p in qs.values()},D)
 def rows(k):return sorted(A[''.join(qs[k])]['all'])
 def native(k):return [v for v in rows(k)if v.startswith('f84v.')]
 tests={k:{'unspaced_f84v':native(k),'unspaced_entire':rows(k)if k in ('cited','control')else len(rows(k)),
  'split':exact(q,N,False),'fused':exact(q,N,True)}for k,q in qs.items()if k in ('cited','control')}
 for k,q in qs.items():
  if k not in tests:
   tests[k]={'unspaced_f84v_end_rows_n':len(native(k)),'unspaced_all_end_rows_n':len(rows(k)),
     'split_exact_starts':exact(q,N,False)['exact'],'fused_exact_starts':exact(q,N,True)['exact']}
 E=edit(''.join(Q),N)
 assert (E[0]==0)==bool(native('cited'))
 return {'file':iv.files[ed],'loci':len(N),'tests':tests,'query_minimum':E,
  'single_locus_minimum':min(edit(''.join(Q),{k:v}) for k,v in N.items()),
  'permutations_f84v':sum(any(x.startswith('f84v.')for x in A[q]['all'])for q in perm),
  'permutations_any_face':sum(bool(A[q]['all'])for q in perm)}
def main():
 unit()
 chk=json.load(open('provenance.json'))
 for p,h in chk.items():assert sha((DATA/p).read_bytes())==h
 demo,qs=artifact();row,q=positive();qs['control']=q
 out={'demo':demo,'queries':qs,'control_row':row,'native':{k:sample(k,qs)for k in iv.files}}
 assert out['native']['ZL']['tests']['control']['split']['exact']
 print(json.dumps(out,indent=1,ensure_ascii=False))
if __name__=='__main__':main()
