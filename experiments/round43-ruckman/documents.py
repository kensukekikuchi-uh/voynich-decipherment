"""Compare two public witnesses; report verbatim diagnostics by position rather than releasing translations."""
from beam import *
def documents():
 assert os.environ.get('PYTHONHASHSEED')=='0'
 pg,seq,loc,g=ivtff()
 pre,suf,*_=valid(seq);ws=pg['f1r']
 q=read('METHODOLOGY.md').split('## Phase 10:',1)[1].split('\n> ',1)[1].split('...',1)[0].lower().split()
 last=read('README.md').split('### Phase 10:',1)[1].split('\n> ',1)[1].splitlines()[0].lower().split('...')[-1].split()
 out=dict(METH_length=len(q),METH_digest=digest(q),METH_vs_README_prefix=compare(q[:27],default_excerpt()),methods={})
 bins=defaultdict(list);t={w:parts(w,pre,suf) for w in sorted(set(seq))}
 for w,k in t.items():bins[len(w),k].append(w)
 alt={w:x[(i+1)%len(x)] for x in bins.values()for i,w in enumerate(x)}
 out['METH_changed_indices']=[i+1 for i,w in enumerate(ws[:len(q)]) if alt[w]!=w]
 out['METH_examples']={i+1:dict(locus=loc['f1r'][i],original=ws[i],changed=alt[ws[i]],morphemes=t[ws[i]]) for i in (2,17,18,19,30)}
 for i,j in [(True,True),(False,True),(True,False),(False,False)]:
  k=f'add{int(i)}gap{int(j)}'
  mod=Beam(corpus(i,j)[0])
  keys=[t[w] for w in ws]
  res=mod.decode(keys)
  assert keys==[t[alt[w]] for w in ws]
  same=compare(q,res[:len(q)])
  matches=[n+1 for n in range(len(ws)+1-len(q)) if res[n:n+len(q)]==q]
  allowed=[n+1 for n in range(len(ws)+1-len(last)) if all(w in mod.choices(p) for p,w in zip(keys[n:],last))]
  out['methods'][k]=dict(METH=same,matches=matches,allowed_last=allowed,README_outcomes={n:compare(last,res[n-1:n-1+len(last)]) for n in allowed})
 return out
if __name__=='__main__':print(json.dumps(documents(),indent=2,sort_keys=True))
