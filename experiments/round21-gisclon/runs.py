"""Post-plan sensitivity: split words at figure interruptions as well as row ends."""
from position import *
def runs(ed):
 D,U,L=irows(ed);S=(R/iv.files[ed][0]).read_text(encoding='latin1')
 runs=defaultdict(list)
 for raw in S.splitlines():
  if not (m:=re.match(r'^<(f[^.>]+[.]\d+),(.+?)>\s*(.+)$',raw)):continue
  k,l,b=m.groups();p=k.split('.')[0]
  if l[1:2]!='P':continue
  if L[p]!='H':continue
  chunks=[re.sub(r'<[^>]*>','',g.lower()) for g in re.split(r'<[-~]>',b)]
  assert '.'.join(chunks)==D[p][k]
  runs[k]=chunks
 assert len(runs)==sum(len(v)for p,pars in U.items()if L[p]=='H'for v in pars.values())
 out={}
 for join in (False,True):
  t=[(k,iv.terms('.'.join(v),join))for k,v in runs.items()]
  z=[(k+'#'+str(j+1),iv.terms(u,join))for k,v in runs.items() for j,u in enumerate(v)]
  part=out['join' if join else 'split']={}
  for seq in [P,P[::-1],T,T[:2],T[1:]]:
   rec=part['.'.join(seq)]={}
   for scope,source in [('row',t),('run',z)]:
    rec[scope]=describe(source,seq,True)
   assert rec['row']['frequency']==rec['run']['frequency']
 out['split_points']={k:runs[k]for k in ('f2r.7','f2r.12','f21r.1','f21r.2')}
 return out
if __name__=='__main__':print(json.dumps({ed:runs(ed)for ed in iv.files},indent=1))
