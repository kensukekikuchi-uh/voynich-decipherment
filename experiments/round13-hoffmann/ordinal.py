"""No author semantics as inputs except the Group I code. Preserve parsed ordinal."""
from analyze import *
def claims(p):
 pat=r'(?i)(f99r|f101v)(?: \(part\))?, (\d+)(?:st|nd|rd|th) row, (\d+)(?:st|nd|rd|th) label,[\s\uf020]*([\uf021-\uf0ff]+)'
 rows=[]
 for n in range(140,216):
  for m in re.finditer(pat,p[n]):
   f,r,j,s=m.groups(); t=''.join(chr(ord(a)-0xf000) for a in s)
   rows.append(dict(sheet=n,face=f,row=int(r),n=int(j),code=t,eva=eva(t),fit=n in (183,213)))
 assert sum(len(re.findall(r'(?i)\bf(?:99r|101v)\b',p[n]))for n in range(140,216))==len(rows)+1==19
 assert '3rd row, 1st image' in p[174] and 'no label' in p[174]
 assert len(set((a['face'],a['row'],a['n'])for a in rows))==len(rows)
 return rows
R={
 'f99r':{1:[2,3,4,5,(6,7),8,9,10,11],2:[12,13,14],3:list(range(20,28)),4:list(range(33,41)),5:[46]},
 'f101v':{1:list(range(1,10)),2:list(range(10,19))}}
M={'f99r':['fixed','five_with_containers','four','four_with_containers'],'f101v':['fixed','shift_minus_1','shift_plus_1']}
def get(a,condition):
 f,r,j=a['face'],a['row'],a['n']
 if condition.startswith('four'):
  r={1:1,2:3,3:4,4:5}.get(r,0)
 if condition=='shift_minus_1': j-=1
 if condition=='shift_plus_1': j+=1
 order=R[f].get(r,[])
 if condition.endswith('_with_containers')and r in (1,3,4,5):order=[{1:1,3:19,4:32,5:45}[r]]+order
 if not 1<=j<=len(order):return []
 k=order[j-1]
 return [f+'.'+str(v)for v in (k if isinstance(k,tuple)else(k,))]
def evalord(gs,condition,g,c):
 z=[]
 for a in gs:
  locs=get(a,condition)
  words=[w for loc in locs for w in c[loc][0]]
  misses=sum(c[loc][1]for loc in locs)
  rec={**a,'loci':locs,'words':words,'partial_or_absent':bool(misses or not words)}
  if words and not misses:
   p=[g.parses(w) for w in words]; best=[q for v in p for q in g.best(v)]
   rec.update(preferred_components=[eva(q[0])for q in best],
     best=any(q[0]==a['code']for q in best),
     legal=any(q[0]==a['code']for v in p for q in v),
     exact_unparsed=a['eva'] in words,
     prefix=any(w.startswith(a['eva'])for w in words))
  z.append(rec)
 def tab(rr):
  v=[t for t in rr if not t['partial_or_absent']]
  return {'n':len(rr),'clear':len(v),**{k:sum(t[k]for t in v)for k in ('best','legal','exact_unparsed','prefix')}}
 return {'all':tab(z),'without_reused_cases':tab([r for r in z if not r['fit']]),'rows':z}
def run2(pages,root):
 g=Grammar(pages)
 assert hashlib.sha256('\f'.join(pages[1:]).encode()).hexdigest()=='a049c3e318299e3bba03165b0ba076463de66d7a1f329f0d28c4465ef6d54cb1'
 gs=claims(pages)
 out={}
 for fn in FILES:
  c={l:(w,m)for l,r,w,m in native(root/fn)if r[1]=='L' and l.split('.')[0] in R}
  out[fn]={f:{scenario:evalord([a for a in gs if a['face']==f],scenario,g,c) for scenario in modes} for f,modes in M.items()}
 return out
if __name__=='__main__':print(json.dumps(run2(doc(sys.argv[1]),Path(sys.argv[2])),indent=1))

