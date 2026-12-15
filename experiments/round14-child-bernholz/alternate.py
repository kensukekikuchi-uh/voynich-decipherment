"""Reconstruct the single favorable f76r alignment, test other published passages."""
from audit import *
fixed={'q':'g','o':'o','k':'t','a':'a','r':'r','sh':'ŕ','e':'i','d':'ð','y':'ã','l':'h','ch':'ĺ','t':'θ'}
def alt_train(d):
 p=d['f76r'][13]; v=cells(p[2])
 w=v[5:11];assert len(w)==6 and w[-1].endswith('l')
 u=[*w[:-1],w[-1][:-1],w[-1][-1:]]
 obs=defaultdict(set)
 for lhs,rhs in zip(u,t76):
  z=units(lhs,True);assert len(z)==len(rhs)
  for a,b in zip(z,rhs):obs[a].add(b)
 assert all(len(v)==1 for v in obs.values())
 trusted={a:next(iter(v))for a,v in obs.items()}
 assert trusted==fixed
 return [dict(raw=v0,shown_vms=record,expected=goal)for v0,record,goal in zip(w+[''],u,t76)]
def align(raw,e):
 u=units(raw,True);p=read_words(u,fixed)
 equal=p is not None and len(p)==len(e)
 return dict(raw=raw,expected=e,out=p,glyph_units=u,
   unknown_units=None if u is None else [k for k,a in enumerate(u,1)if a not in fixed],
   same_length=equal,strict=p==e,
   conflict_positions=[i for i,(x,y)in enumerate(zip(p,e),1)if x not in ('?',y)] if equal else None)
def extended(edition,p,d,g):
 texts={}
 a=p.read_bytes()
 assert hashlib.sha256(a).hexdigest()==S['transcriptions'][edition]['sha256']
 for v in a.decode('latin1').splitlines():
  m=re.fullmatch(r'<(f23r|f65r)\.(\d+),(.{3})>[ \t]*(.+?)\s*',v)
  if m:texts.setdefault(m[1],[]).append((int(m[2]),m[3],m[4]))
 assert len(texts['f65r'])==1 and texts['f65r'][0][:2]==(1,'@Lp')
 assert texts['f23r'][0][:2]==(1,'@P0')
 p65=cells(texts['f65r'][0][2],g);p23=cells(texts['f23r'][0][2],g)
 get80=audit_given_80(d,g)
 return dict(f76_author_favorable=alt_train(d),
             f23r={'locus':1,'position':2,'outcome':align(p23[1],'ðĺðois')},
             f65r={'locus':1,'raw_parts':p65,'admitted':len(p65)==3,
                   'outcome':[align(x,y)for x,y in zip(p65,['oθeis','ðes','ahes'])] if len(p65)==3 else []},
             before_read_f80_f106=False,diagnostic_80=get80,diagnostic_106=[
                dict(locus=n,position=i,**align(cells(d['f106v'][n-1][2],g)[i-1],z))
                for n,t in train.items()for i,z in t.items()])
def audit_given_80(d,g):
 cc=cells(d['f80v'][19][2],g)
 a=[]
 for i in range(len(cc)-2):
  w=cc[i:i+3]
  if scan80([units(v,True)for v in w]):
   a.append(dict(locus=20,slot=i+1,read=[align(x,y)for x,y in zip(w,t80)]))
 assert len(a)==1
 return a[0]
def run_alt():
 r={}
 for name,p in [('ZL',ZL),('IT',IT)]:
  d=read(p,name)
  r[name]={str(x):extended(name,p,d,x)for x in [False,True]}
 return dict(key=fixed,conditions='Only alternate fit, not public original key. f65r/f23r additional locations for this fit; all readings originally published, and f80v/f106v were already inspected.',outcomes=r)
if __name__=='__main__':
 r=run_alt();check_save('alt_results.json',r)
 for e,rs in r['outcomes'].items():
  for mode,z in rs.items():
   print(e,mode,z['f23r']['outcome']['out'],[(a['out'],a['conflict_positions'])for a in z['f65r']['outcome']])

