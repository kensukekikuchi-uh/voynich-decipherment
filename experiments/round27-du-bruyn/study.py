"""Do not gloss mixed Appendix labels. Count raw preimages only; 0 ≠ a semantic decision."""
from evidence import checked,digest,R,source,yale
from collections import Counter,defaultdict
import re,sys,json
B=R/'round20-bhati'
checked(B/'locations.py','7720fb66de9872c9f954cf19c9937687378f433626d28a7ef5caa4e17ec4f144')
checked(B/'table.py','3e78cba477e6fecedecfeb9541274dd539629903122ac0a76d54f634f71c2c2c')
sys.path.insert(0,str(B))
import locations as iv
iv.files['RFred']=('calendar/RF1b-er.txt','eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2')

def face(p):
 return p.split('.')[0].rstrip('0123456789')
def strict_fragments(ed):
 # Retain any physical section interruption as a barrier in strict matches.
 rel,h=iv.files[ed];text=checked(R/rel,h).decode('latin1')
 for x in text.splitlines():
  m=re.match(r'^<(f[^.>]+[.]\d+)(?:[,;][^>]*)?>\s*(.+)$',x)
  if not m:continue
  loc,raw=m.groups()
  raw=re.sub('<[^>]*>','',raw.lower().replace('<->','|').replace('<~>','|'))
  for i,part in enumerate(raw.split('|')):
   if part:yield loc,i+1,part
def strict_index(frags,ns,join):
 idx=defaultdict(list)
 for k,i,part in frags:
  W=iv.terms(part,join)
  for j in range(len(W)):
   for n in ns:
    a=W[j:j+n]
    if len(a)==n and all(map(iv.clear,a)):idx[tuple(a)].append((k,i,j+1))
 return idx

def controls(F,rows):
 d={}
 for r,(f,Q)in enumerate(rows):
  n=len(Q)
  for loc,i,part in F:
   if face(loc)!=f:continue
   pieces=part.split('.')
   for j in range(len(pieces)-n+1):
    sl=pieces[j:j+n]
    if all(map(iv.clear,sl)):
     d[r]=((loc,i,j+1),tuple(sl));break
   if r in d:break
 return d

def search(ed,rows,idf):
 d=iv.sample(ed);F=list(strict_fragments(ed));assert set(k for k,i,part in F).issubset({k for D in d.values()for k in D})
 widths=sorted({1}|{len(Q)for f,Q in rows})
 split,join=(strict_index(F,widths,b)for b in [False,True])
 plus=controls(F,rows)
 terms=set(idf)|{w for f,Q in rows for w in Q}
 phrases={''.join(W)for f,W in rows}|{''.join(W)for j,W in plus.values()}
 hits=iv.multimask(phrases|terms,d)
 def where(m,f):return [k for k in m if face(k[0])==f]
 def masks(q,f):
  obj={}
  for ty in ['named','all']:
   ks=hits[q][ty];obj[ty]={'n_loci_corpus':len(ks),'n_target':sum(face(x)==f for x in ks),'eg_target':sorted(k for k in ks if face(k)==f)[:2],'eg_corpus':sorted(ks)[:3]}
  return obj
 out=[]
 for i,(f,Q)in enumerate(rows):
  T=tuple(Q);s=''.join(T);P=[p for p in d if face(p)==f]
  w=[[len(where(lookup[(a,)],f))for a in Q]for lookup in [split,join]]
  loc=[len(where(lookup[T],f))for lookup in [split,join]]
  rawseq=[len(lookup[T])for lookup in [split,join]]
  md=dict(index=i,scope='diplomatic_example' if not i else 'appendix_literal_diagnostic_only',folio=f,panels=P,
      source_sha256=digest(' '.join(Q).encode()),wordcount=len(Q),charcount=len(s),target_strict_split_join=loc,corpus_strict_split_join=rawseq,
      target_single_split_join=w,unspaced=masks(s,f),control=None)
  if i in plus:
   l,Qc=plus[i];allc=split[Qc];qc=''.join(Qc);assert any(x[:2]==l[:2]for x in allc)
   u=masks(qc,f);assert u['named']['n_target']>0
   md['control']=dict(locus_fragment_word=l,words_sha256=digest(' '.join(Qc).encode()),strict_target=len(where(allc,f)),strict_other=len(allc)-len(where(allc,f)),unspaced=u)
  out.append(md)
 a=out[1:];valid=[q for q in a if q['panels']];ctrl=[q['control']for q in out if q['control']];unique={tuple(q['locus_fragment_word']):q['words_sha256']for q in ctrl}
 return dict(corpus_file_hash=iv.files[ed][1],loci=sum(len(x)for x in d.values()),strict_fragments=len(F),appendix=dict(in_transcription=len(valid),absent=[q['folio']for q in a if not q['panels']],n_exact_target=sum(any(q['target_strict_split_join'])for q in valid),n_individually_attested_all_terms=sum(all(x or y for x,y in zip(*q['target_single_split_join']))for q in valid),n_relaxed_target=sum(q['unspaced']['all']['n_target']>0 for q in valid),n_relaxed_any_face=sum(q['unspaced']['all']['n_loci_corpus']>0 for q in a)),controls=dict(n=len(ctrl),different_locus_starts=len(unique),different_sequences=len({q['words_sha256']for q in ctrl}),n_exact=sum(q['strict_target']>0 for q in ctrl),n_exact_off_face=sum(q['strict_other']>0 for q in ctrl),n_permissive=sum(q['unspaced']['named']['n_target']>0 for q in ctrl),n_permissive_off_face=sum(q['unspaced']['all']['n_loci_corpus']>q['unspaced']['all']['n_target']for q in ctrl)),
   table_and_example={t:dict(corpus_strict_split_join=[len(v[(t,)])for v in [split,join]],f1r_strict_split_join=[len(where(v[(t,)],'f1r'))for v in [split,join]],f3r_strict_split_join=[len(where(v[(t,)],'f3r'))for v in [split,join]],unspaced=masks(t,'f1r'),f3r_all=masks(t,'f3r')['all']['n_target'])for t in [*idf,*rows[0][1]]},rows=out)

if __name__=='__main__':
 iv.check();iv.multcheck()
 idf,rows=source()
 result=dict(plan_sha256=digest((__import__('pathlib').Path(__file__).resolve().parent/'PLAN.md').read_bytes()),primary_words=rows[0][1],yale=yale(rows),tests={ed:search(ed,rows,idf)for ed in iv.files})
 print(json.dumps(result,ensure_ascii=False,indent=2))
