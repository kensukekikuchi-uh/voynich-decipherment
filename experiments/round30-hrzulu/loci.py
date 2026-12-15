"""IVTFF locus and out-of-example domain checks using the locked literal decoder only."""
from domain import *
import csv
B=R/'round27-du-bruyn'
get(B/'study.py','7f25e61ce30edca020f083fef27b5bc6255353e96a56d55345e83986e094faa9')
get(B/'evidence.py','5f6a31e3b15b2377452b8e9c34698e5b54fb14e73a3bd6b9ba0cbcdd9efbb1e6')
sys.path.insert(0,str(B))
from study import iv,search,strict_fragments,face
leaves={int(f[1:-1])for f,W in samples}
def locate(ed):
 w=search(ed,samples,[])
 # search() also has a summary specialized to its old appended cases. Ignore it; all 10 cases equal status.
 rows=w['rows']
 assert len(rows)==10 and [x['folio'] for x in rows if not x['control']]==(['f1v']if ed=='ZL'else[])
 for r in rows:
  del r['scope']
  case=samples[r['index']][1]
  r['missing_singletons']=[t for i,t in enumerate(case)if not any(z[i]for z in r['target_single_split_join'])]
 return dict(sha256=w['corpus_file_hash'],n_covered=sum(bool(x['panels'])for x in rows),strict=sum(any(x['target_strict_split_join'])for x in rows),strict_anywhere=sum(any(x['corpus_strict_split_join'])for x in rows),loose=sum(x['unspaced']['all']['n_target']>0 for x in rows),loose_anywhere=sum(x['unspaced']['all']['n_loci_corpus']>0 for x in rows),all_words_attested_individually=sum(not x['missing_singletons']for x in rows),controls=w['controls'],rows=rows)
def subset(p):return p.startswith('fRos') or int(re.match(r'^f(\d+)',p)[1])not in leaves
def record(k,i,w):
 r,G,t=structure(w);assert reference(w)==(r,G,t)
 return k,i,w,r,t,G
def stats(rows,examples=False):
 N=len(rows)
 counts=Counter(r if r in L else '*exception*'if tt=='exception'else'*unknown*'for k,i,w,r,tt,g in rows)
 known=N-counts['*unknown*']
 return dict(n=N,known=known,by_lexicon=known-counts['*exception*'],direct_exceptions=counts['*exception*'],by_type=Counter('root'if r in L else 'exception'if tt=='exception'else 'unknown'for w,(r,g,tt)in {w:(r,g,tt)for k,i,w,r,tt,g in rows}.items()),
   all_root_counts={r:counts[r]for r in L},
   gallows=Counter(G or'-' for k,i,w,r,tt,G in rows),
   k_not_f=[k for k,i,w,r,tt,g in rows if 'k'in g and 'f'not in g] if examples else None,
   f_not_k=[k for k,i,w,r,tt,g in rows if 'f'in g and 'k'not in g] if examples else None,
   lexical_hits=[[k,i,w,r if r in L else 'exception',g]for k,i,w,r,tt,g in rows if r in L or tt=='exception']if examples else None)
def classify(ed):
 data=iv.sample(ed)
 path,sha=iv.files[ed]
 kinds={}
 for line in get(R/path,sha).decode('latin1').splitlines():
  if m:=re.match(r'^<(f[^.>]+\.\d+),.([A-Za-z0-9]{2})>',line):kinds[m[1]]=m[2]
 kept={p for p in data if subset(p)}
 assert not any('f'+str(i)+'r' in kept or 'f'+str(i)+'v'in kept for i in leaves)
 labels=defaultdict(list);all_labels=Counter()
 for p in kept:
  for k,s in data[p].items():
   if kinds.get(k)in ['Lf','Lc']:
    all_labels[kinds[k]]+=1
    s=s.strip('.')
    if iv.clear(s):labels[kinds[k]].append(record(k,1,s))
 for g in labels:labels[g].sort()
 all_words=[];all_slots=0
 for k,i,frag in strict_fragments(ed):
  if not subset(k):continue
  for j,w in enumerate(frag.split('.')):
   if w:
    all_slots+=1
    if iv.clear(w):all_words.append(record(k,j+1,w))
 summary={g:stats(labels[g],True)for g in ['Lf','Lc']}
 return dict(other_panels=len(kept),dot_units=all_slots,clear=stats(all_words),label_loci=all_labels,clear_single=summary),labels
def main():
 iv.check();iv.multcheck()
 diag={e:locate(e)for e in iv.files}
 A={};B={}
 for e in ['IT','ZL']:A[e],B[e]=classify(e)
 aligned={}
 for cat in ['Lf','Lc']:
  joint=sorted(set(B['IT'][cat])&set(B['ZL'][cat]));aligned[cat]=stats(joint,True)
 return dict(excluded_leaves=sorted(leaves),claims=diag,others=A,identical_labels=aligned)
if __name__=='__main__':print(json.dumps(main(),ensure_ascii=False,indent=2,sort_keys=True))

