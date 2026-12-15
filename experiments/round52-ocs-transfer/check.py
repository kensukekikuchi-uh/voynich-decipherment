"""Fixed Per-Ankh examples and independent yer-reconstruction test; no third-party code execution."""
import gzip, hashlib, json, os, re, subprocess, sys
from pathlib import Path
def main():
 d=Path(os.environ['VOY_MARG_DATA'])
 files=json.loads(Path('sources.json').read_text())
 for f,p in files.items():
  name=d/f
  if '--get' in sys.argv and not name.exists():
   data=subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','75',p['url']])
   assert hashlib.sha256(data).hexdigest()==p['sha256'], f
   with name.open('xb') as out: out.write(data)
  assert hashlib.sha256(name.read_bytes()).hexdigest()==p['sha256'],f
 out={}
 import ast,random,collections,statistics
 from collections import Counter,defaultdict
 assert hashlib.sha256(Path('PLAN.md').read_bytes()).hexdigest()=='7c9c81511c69c78985e8e8e2560c36297355329647756aaa0019485a3c65037c'
 data={a.targets[0].id:ast.literal_eval(a.value) for a in ast.parse((d/'m51pa1.py').read_text()).body if isinstance(a,ast.Assign)}
 legend=data['PER_ANKH_DATABASE']
 allowed={s.upper() for s in data['ALLOWED_ONSETS']}
 vowels=set('АОУЕИЫ')
 soft=set('ЗМДЦ')
 values=set(legend.values())
 def restore(raw):
  # Use uppercase input, in keeping with the published mapping.
  return ''.join(c if c in vowels or (i+1<len(raw) and (raw[i+1] in vowels or raw[i:i+2] in allowed))
   else c+('ь' if i+1<len(raw) and c in soft else 'ъ')
   for i,c in enumerate(raw))
 def code(w,key=legend):
  return ''.join(key[c] for c in w.lower())
 def ivtff(suffix):
  for ln,t in enumerate((d/suffix).read_text(encoding='latin1').splitlines(),1):
   m=re.fullmatch(r'<(f[^, >]+\.\d+),.(..)>(.*)',t)
   if not m:continue
   loc,kind,s=m.groups()
   s=s.replace('<->','|').replace('<~>','|')
   s=re.sub(r'<[^>]*>','',s).strip()
   s=re.sub(r'\[([^\]:]+):[^\]]+\]',r'\1',s)
   s=s.translate(str.maketrans('','','{}!\'')) # unknowns retained
   yield loc,kind,s,ln
 def normalize(w):
  return w.lower().translate(str.maketrans({'і':'и','ѹ':'у','ꙋ':'у','ꙑ':'ы'})).upper()
 def noyer(w):
  return w.replace('Ь','').replace('Ъ','')
 permutations=[]
 rng=random.Random(510815)
 for _ in range(1999):
  rename={}
  for pool in (sorted(values & vowels),sorted(values-vowels)):
   perm=pool[:];rng.shuffle(perm)
   rename.update(zip(pool,perm))
  permutations.append(str.maketrans(rename))
 import functools
 @functools.lru_cache(None)
 def subset(raw):
  return [i for i,p in enumerate(permutations) if restore(raw.translate(p)).upper() in dictionary]
 def score(words):
  fs=Counter(words)
  hits={w:c for w,c in fs.items() if restore(code(w)).upper() in dictionary}
  actual=sum(hits.values())
  abstract=Counter(code(w) for w in words)
  null=[0]*len(permutations)
  for raw,n in abstract.items():
   for i in subset(raw):null[i]+=n
  return dict(n=len(words),n_types=len(fs),hits=hits,total_hits=actual,n_type_hits=len(hits),
              null_hist=sorted(Counter(null).items()),p=(1+sum(s>=actual for s in null))/2000)
 probes={w:restore(code(w)).upper() for w in ['ydy','dan','dal','kol']}
 anchors=set(probes.values())
 assert anchors=={'ИДИ','ДАНЪ','ДАЛЪ','КОЛЪ'}
 def valid(tok):
  base=noyer(tok)
  return bool(base) and set(base)<=values
 def corpus(f):
  toks=[];pairs=[];references=defaultdict(list)
  prev=None
  for line in (d/f).read_text().splitlines():
   if line.startswith('# sent_id = '):sent=line[12:];prev=None
   if not line or not line.split('\t')[0].isdigit():continue
   i,w,lem,tag,*_=line.split('\t')
   tok=normalize(w)
   toks.append(tok)
   if tok in anchors:references[tok].append((sent,int(i),lem,tag))
   if prev and prev[1]+1==int(i):
    pairs.append((prev[0],tok,sent,prev[1]))
   prev=tok,int(i)
  return toks,pairs,references
 train,T,train_refs=corpus('m51ocs0.conllu')
 test,U,test_refs=corpus('m51ocs1.conllu')
 dictionary={t for t in train if valid(t) and len(noyer(t))>=3}
 assert len(dictionary)==6783
 pairlex={}
 for a,b,s,i in T:pairlex.setdefault((a,b),[s,i])
 def as_new(a,b):
  return restore(noyer(a)).upper(),restore(noyer(b)).upper()
 def group(P,focal,minimum):
  allX=[(a,b,s,i) for a,b,s,i in P if not focal or a in anchors or b in anchors]
  eligible=[(a,b,s,i) for a,b,s,i in allX if valid(a) and valid(b) and min(len(noyer(a)),len(noyer(b)))>=minimum]
  possible=[(a,b) for a,b,s,i in eligible if as_new(a,b)==(a,b)]
  hits=[(s,i,as_new(a,b),pairlex[as_new(a,b)]) for a,b,s,i in eligible if as_new(a,b) in pairlex]
  return dict(unfiltered=len(allX),eligible=len(eligible),recoverable=len(possible),distinct_recoverable=len(set(possible)),
              original_in_train=sum((a,b) in pairlex for a,b,s,i in eligible), restored_in_train=len(hits),
              distinct_restored_hits=len(set(h[2] for h in hits)),one_example=hits[:1])
 def stats(P,refs):
  return {'forms':{t:[len(r),dict(Counter(x[2]+' '+x[3] for x in r)),r[0][:2]] for t,r in refs.items()},
          'anchor_plus_any':group(P,True,1),'anchor_plus_3up':group(P,True,3),'general_3up':group(P,False,3)}
 out['OCS']={'train':stats(T,train_refs),'test':stats(U,test_refs)}
 for tr,f in [('ZL','m47fixzl.txt'),('IT','IT2a-n.txt'),('RF','RF1b-e.txt'),('VT','VT0e-n.txt')]:
  bypos=[];pools=defaultdict(list);pairs=[];folios=set()
  for loc,kind,s,lineno in ivtff(f):
   leaf=loc.split('.')[0]
   if not re.fullmatch(r'f(?:2v|(?:[3-9]|[1-4]\d|5[0-6])[rv])',leaf) or not kind.startswith('P'):continue
   folios.add(leaf)
   for sec,part in enumerate(s.split('|')):
    st=None
    for i,w in enumerate([w for w in part.replace(',','').split('.') if w],1):
     read=re.fullmatch('[a-z]+',w) and set(w)<=set(legend)
     j=len(bypos)
     bypos.append((loc,sec+1,i,w,restore(code(w)).upper() if read else ''))
     if st!=None:pairs.append((st,j))
     if read and w not in probes:pools[leaf,min(6,len(w))].append(j)
     st=j
  form=[x[4] for x in bypos]
  fp=[(j,k) for j,k in pairs if bypos[j][3] in probes or bypos[k][3] in probes]
  pool_idxs=sorted({(bypos[j][0].split('.')[0],min(6,len(bypos[j][3]))) for pair in fp for j in pair})
  def compare(P,minimum):
   usable=[(j,k) for j,k in P if form[j] and form[k] and min(len(bypos[j][3]),len(bypos[k][3]))>=minimum]
   hits=[(bypos[j][:4],bypos[k][3],form[j],form[k],pairlex[(form[j],form[k])]) for j,k in usable if (form[j],form[k]) in pairlex]
   return dict(n=len(P),eligible=len(usable),both_in_lex=sum(form[j] in units and form[k] in units for j,k in usable),
     n_hits=len(hits),distinct=len({(x[2],x[3]) for x in hits}),items=hits)
  units={t for t in train if valid(t)}
  sel=compare(fp,1)
  counts=[];rng=random.Random(521008);arr=form[:]
  for _ in range(1999):
   for key in pool_idxs:
    idx=pools[key]
    if len(idx)<2:continue
    values1=[form[j] for j in idx];rng.shuffle(values1)
    for j,w in zip(idx,values1):arr[j]=w
   counts.append(sum((arr[i],arr[j]) in pairlex for i,j in fp))
  p=(1+sum(n>=sel['n_hits'] for n in counts))/2000
  out[tr]=dict(n_folios=len(folios),n_total=len(form),anchors=dict(Counter(w for _,_,_,w,_ in bypos if w in probes)),
   length3=score([w for _,_,_,w,e in bypos if e and len(w)==3]),
   length4up=score([w for _,_,_,w,e in bypos if e and len(w)>3]),
   anchor_plus_any=sel,anchor_plus_3up=compare(fp,3),general_3up=compare(pairs,3),
   order_null_hist=sorted(Counter(counts).items()),p_order=p)
 print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=='__main__':main()

