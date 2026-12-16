"""Secondary implementation of edges; secondary solver by reader V for selected numerical optima."""
from intervals import *
def independently_read(ed,alphabet,rev):
 lines={}
 rx=re.compile('|'.join(sorted(alphabet,key=len,reverse=True)))
 def convert(w):
  m=rx.findall(w)
  return tuple(1+alphabet.index(x)for x in m) if ''.join(m)==w else None
 for raw in (R/editions[ed]).read_bytes().decode('latin1').split('\n'):
  if not raw.startswith(('<f58r.','<f58v.')):continue
  pos,content=raw[1:].split('>',1);place,t=pos.split(',')
  assert t[-2:]in ('P0','Pc')
  s=re.sub(r'<([^<>]*)>','',content.strip())
  parts=s.split('.');edges={}
  outer=-1
  # Work with independent dot-only spans. Enumerate every pair straddling a
  # comma or the mandatory dot, without selecting complete parses.
  for m,c in enumerate(parts):
   left=[outer]+[outer+1+j for j,x in enumerate(c)if x==',']+[outer+1+len(c)]
   def keep(i,j,k):
    a,b=convert(s[i+1:j].replace(',','')),convert(s[j+1:k].replace(',',''))
    v=((b[::-1],a[::-1])if rev else (a,b))if a and b else None
    assert (i+1,j,k)not in edges
    edges[i+1,j,k]=v
   # Triple of edge indices within a single dot span.
   for i,j,k in itertools.combinations(left,3):keep(i,j,k)
   if m:
    for i,k in itertools.product(prev[:-1],left[1:]):keep(i,outer,k)
   outer=left[-1];prev=left
  assert place not in lines
  lines[place]=edges
 assert len(lines)==80
 return [(a,b,c)for a,v in lines.items()for b,c in v.items()]
def peer_solver(binary,td,t):
 p=Path(td)/'in.txt';p.write_bytes(t)
 r=subprocess.check_output([str(binary),str(p)]).decode().strip()
 u,x,_,m=[int(x.split('=')[-1])for x in r.split()];assert u==x
 return {'best':u,'active':m,'digest':sha(t)}
def main():
 a=json.loads(Path('calendar.json').read_text());b=json.loads(Path('exact.json').read_text())
 s=json.loads(Path('strict.json').read_text());f=json.loads(Path('full.json').read_text())
 d=json.loads(Path('intervals.json').read_text())['analysis']
 ref,loc=getref();orig,_,ex=bibrefs();fixed,_,ex1=bibrefs(True);assert ex==ex1
 changed=(orig^fixed)&set(loc)
 assert len(changed)==4
 assert s['actual']==f['actual']
 for k,t in s['analysis'].items():
  other=f['analysis'][k]
  for x in ('best','witness','witness_matches','n_optimal','calendars','Pubs'):assert t[x]==other[x]
 for c in ed53:
  seq=calendar(c)[0]
  assert not any(z in changed for _,__,z in real('all',seq))
 for k,t in b['scores'].items():
  for x,u in t['subset'].items():assert u['witness_subset_score']==t['best']
  for u in f['analysis'][k]['calendars'].values():assert u['native']['main_witness']==u['native']['max']==f['analysis'][k]['best']
 assert calendar('Torat')[0][1,1,3][5:7]==ref['Genesis.1.14.2:3'][28:30]==tuple('כך אמרו'.translate(fold).split())
 assert ref['Genesis.1.14.2:3'][28:30]not in fixed
 # One input repeated twice. Counted starts, not independent statements.
 row=[t for k,y,t in page('f58r','ZL')if k==5][0]
 words=native_groups(row);query=physical('ZL',True,False)[0]['f58r.5']
 assert words[5:7]==words[8:10]==['char','ar']
 target=ref['Genesis.31.13.1:4'][2:4];assert target==('האל','אל')
 hit=[(j,*v)for j,*v in b['scores']['ZL-S-F']['witness_matches']if v[0]=='f58r.5']
 assert hit==[(37,'f58r.5',6,'Genesis.31.13.1:4',3),(40,'f58r.5',9,'Genesis.31.13.1:4',3)]
 detail={'first_pair':ex,'second_pair_after_WLC':ref['Genesis.1.14.2:3'][28:30],'editions_changed_on_WLC':len(changed),'repeated':{'source':'f58r.5','starts':hit,'signIDs':query[5:7],'example':target,'known_in_WLC':target in fixed,'native_R49':[render(w,'R49')for w in query[5:7]],'native_R50':[render(w,'R50')for w in query[5:7]]}}
 readings={};peer={}
 assert sha(Path('peer.cpp').read_bytes())=='d2e17b875a5e9bc3d4ddf61ece47b54a3093d8972d47fbd298ad2b6b8a749552'
 with tempfile.TemporaryDirectory()as t:
  binary=Path(t)/'peer'
  subprocess.run(['g++','-std=c++20','-O3','peer.cpp','-o',str(binary)],check=True)
  idx=groupidx(loc)
  for name,item in d.items():
   ed,label,order=name.split('-');alpha=AA[item['alphabet_index']];rev=order=='R'
   u=independently_read(ed,alpha,rev)
   q,pars=distinct(inputs(ed,alpha,rev))
   assert sorted(u)==sorted(q)
   readings[name]={'pairs':len(u),'known':sum(w is not None for _,__,w in u),'sha256':sha(dump(sorted(u)).encode())}
   if name in ('ZL-mi-F','ZL-mi-R'):
    txt,stats,_=make(u,idx)
    pp=peer_solver(binary,t,txt)
    assert pp['best']==item['opt_over_union']['best']and pp['active']==stats['local']
    peer[name]=pp
    print(name,pp,flush=True)
 save('cross.json',dict(detail=detail,edges=readings,independent_cpp=peer))
if __name__=='__main__':main()
