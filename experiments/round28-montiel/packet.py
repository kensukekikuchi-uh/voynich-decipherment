"""Source list and exposed hardcoded diagnostic. Never execute the notebook."""
import os,sys,json,hashlib,re,ast
from pathlib import Path
from collections import defaultdict,Counter
R=Path(os.environ.get('VM_ROOT',Path(__file__).resolve().parent.parent))
def digest(x):return hashlib.sha256(x).hexdigest()
def checked(p,h):
 s=p.read_bytes();assert digest(s)==h,(p,digest(s));return s
for rel,h in [('study.py','7f25e61ce30edca020f083fef27b5bc6255353e96a56d55345e83986e094faa9'),('evidence.py','5f6a31e3b15b2377452b8e9c34698e5b54fb14e73a3bd6b9ba0cbcdd9efbb1e6')]:
 checked(R/'round27-du-bruyn'/rel,h)
sys.path.insert(0,str(R/'round27-du-bruyn'))
from study import iv,controls,strict_fragments,strict_index,face
M=Path(os.environ.get('VM_MONT',R/'mont'))
A=Path(os.environ.get('VM_ALC',R.parent/'voy_marginal/m26alc.zip'))
tag='daiin'
def material():
 read=checked(M/'README.md','d8d23172e0ba11492de7f890f991e3c1834cf17aa87eb878727100895daba588').decode()
 raw=checked(M/'voynich_andalusi_decoder.XV.ipynb','0f767e590f1b6f612fb13b45cd87b171d0a6784352063b0c7e0915190dafbf3f')
 cells=[''.join(c['source']) for c in json.loads(raw)['cells']]
 assert len(cells)==65 and 'cierre invariable' in read
 assert '4 (100.0%)' in cells[36] and '100% de posición terminal' in cells[43]
 assert 'df_traducciones' in cells[64] and 'tokens_evidencia.append(limpia)' in cells[64]
 data=ast.literal_eval(re.search(r'evidencias_folios\s*=\s*(\[.*?\n\])',cells[63],re.S)[1])
 extra=re.findall(r'EVA: ([a-z ]+)',cells[59])
 assert 'f107r' in cells[59]and len(extra)==3 and len(data)==9
 rows=[(a.split()[0],b.split()) for a,b in data]+[('f107r',b.split())for b in extra]
 assert all(iv.clear(w) for f,ws in rows for w in ws)
 source_folios=sorted(set(re.findall(r'\bf(\d+)[rv]',read+' '+' '.join(cells))),key=int)
 return rows,source_folios

def transitions(rows):
 flat=[w for p,t in rows for w in t]
 inside=Counter((a,b) for f,t in rows for a,b in zip(t,t[1:]))
 across=Counter((r[-1],s[0]) for (_,r),(_,s) in zip(rows,rows[1:]))
 full=Counter(zip(flat,flat[1:]));assert inside+across==full
 top=[w for w,n in Counter(flat).most_common(10)]
 def show(u):
  internal=sorted((b,v) for (a,b),v in u.items() if a==tag)
  m=[[u[a,b]for b in top]for a in top]
  return {'n_edges':sum(u.values()),'after_daiin':internal,'displayed_edges':sum(map(sum,m)),'matrix':m}
 return dict(n_tokens=len(flat),n_rows=len(rows),n_daiin=flat.count(tag),top=top,shown=show(full),within=show(inside),between=show(across))

def alignment(ed,rows):
 d=iv.sample(ed);F=list(strict_fragments(ed))
 ns={len(q)for f,q in rows}
 split= strict_index(F,ns,False);joined=strict_index(F,ns,True)
 ctl=controls(F,rows)
 mm=iv.multimask({''.join(q) for _,q in rows}|{''.join(t) for a,t in ctl.values()},d)
 results=[]
 for i,(face_id,q)in enumerate(rows):
  def query(t):
   Q=tuple(t);s=''.join(Q)
   def stats(locs):
    named=[z for z in locs if face(z)==face_id]
    return {'target':named,'n_anywhere':len(locs),'off_target_examples':[z for z in locs if face(z)!=face_id][:2]}
   return dict(split=stats([z[0]for z in split[Q]]),join=stats([z[0]for z in joined[Q]]),unspaced=stats(sorted(mm[s]['named'])),unspaced_wildcard=stats(sorted(mm[s]['all'])))
  rec=dict(index=i+1,scope='cell63' if i<9 else 'cell59',folio=face_id,n_tokens=len(q),n_chars=sum(map(len,q)),sha256=digest(' '.join(q).encode()),panels=[p for p in d if face(p)==face_id],occurrences=query(q),control=None)
  rec['token_frequencies']=[sum(w==z for p,D in d.items()if face(p)==face_id for k,j,z in iv.words(D))for w in q]
  if i in ctl:
   a,t=ctl[i];z=query(t);assert z['split']['target'] and z['unspaced']['target']
   rec['control']=dict(start=a,sha256=digest(' '.join(t).encode()),occurrences=z)
  results.append(rec)
 def summarize(group):
  return dict(n=len(group),in_edition=sum(bool(v['panels'])for v in group),
   n_all_singles=sum(all(v['token_frequencies'])for v in group),n_exact=sum(any(v['occurrences'][k]['target']for k in ['split','join'])for v in group),
   n_permissive=sum(bool(v['occurrences']['unspaced_wildcard']['target'])for v in group),n_permissive_anywhere=sum(bool(v['occurrences']['unspaced_wildcard']['n_anywhere'])for v in group),n_controls_recovered=sum(bool(v['control'])for v in group),n_unique_controls=len({v['control']['sha256']for v in group if v['control']}))
 return dict(cell63=summarize(results[:9]),cell59=summarize(results[9:]),rows=results)

def diagram(rows):
 checked(M/'markov.png','10496e4435fe73f787c6a7aa53a352d8e40905506040079e01e6472a31bbb7a4')
 X=[s.split() for s in Path(__file__).with_name('matrix.txt').read_text().splitlines()]
 z=transitions(rows[:9])
 assert z['top']==[w for w,q in X]
 assert z['shown']['matrix']==[list(map(int,q))for w,q in X]
 z['heatmap_cells_matched']=sum(len(q)for w,q in X)
 z['visible_crossings']=[[i+1,a,b,s[-1],t[0]]for i,((a,s),(b,t))in enumerate(zip(rows[:9],rows[1:9]))if s[-1]in z['top'] and t[0]in z['top']]
 return z

if __name__=='__main__':
 iv.check();iv.multcheck()
 rows,named=material()
 print(json.dumps(dict(named_leaves=named,packet=diagram(rows),results={e:alignment(e,rows)for e in iv.files}),indent=2))
