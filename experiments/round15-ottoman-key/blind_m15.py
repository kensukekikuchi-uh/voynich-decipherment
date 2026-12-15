"""Independent static check; does not import, invoke or execute code from the archive.
Usage: python3 -B blind_m15.py path/to/m15sha.zip > blind_m15.json
"""
import sys, zipfile, hashlib, json
from collections import Counter
from pathlib import PurePosixPath
z=zipfile.ZipFile(sys.argv[1])
allowed={
'data/voynich_raw.txt':'4aca4978d7e3c7ddb6401ecc558f35e6f5f84d1eda930b3ec89ee3a6958fa7b6',
'lexicon/voynich_grammar_matrix.json':'81cf0d7e4c15527138ac75597d2fa0e15ba3d4e2de36141a8b865108f3df3a68',
'lexicon/voynich_ottoman_lexicon_top500.json':'239ff88a76cf117b0cf8abfb1a15ad70be981000bb52f3308bfa8e444c487753',
'scripts/01_morphological_parsing.py':'5ab82feeeaf41128637e7d4e6185da5688543f035d183e80fe05bb45914665bd',
'scripts/03_generate_leipzig_gloss.py':'50159cdc508c55a3fb95dd718ffd36c63ff9c6df07a1145dc01a7560f113c878'}
def load(k):
 assert k in allowed
 p,=[a for a in z.namelist() if a.endswith('/'+k)]
 v=z.read(p)
 assert hashlib.sha256(v).hexdigest()==allowed[k],k
 return v.decode('utf-8',errors='ignore')
for n in allowed:
 if n.startswith('scripts/'):load(n)
text=load('data/voynich_raw.txt');lex={t['root']:t for t in json.loads(load('lexicon/voynich_ottoman_lexicon_top500.json'))}
matrix=json.loads(load('lexicon/voynich_grammar_matrix.json'))
assert not matrix.get('prefix_slots') and not matrix.get('suffix_slots')
firsts=set('o qo ch sh da ok ot ol so yk yt sa y po to do al ar s d k t'.split())
lasts=set('y dy edy eedy ain in an on ey hy ry ly my sy ky ty al ol ar or am em n s r l m d g'.split())
targets='f103r f1r f57r f57v'.split()
def splitword(s):
 width1=max([j for j in range(1,min(len(s),3)) if s[:j] in firsts]+[0])
 a=s[:width1];rest=s[width1:]
 width2=max([j for j in range(1,min(len(rest),5)) if rest[-j:] in lasts]+[0])
 b=len(rest)-width2
 return (a or '[NONE]',rest[:b],rest[b:] or '[NONE]')
def skip_markup(s):
 # Drop complete <...> spans; no tag at a line break. Other punctuation is not a word boundary.
 i=0
 while i<len(s):
  if s[i]=='<':
   j=s.find('>',i+1)
   if j>i+1:
    i=j+1;continue
  yield s[i];i+=1
def rows():
 fol='f1r';loc='f1r.1'
 for raw in text.splitlines():
  line=raw.strip()
  if not line or line[0]=='#':continue
  if line.startswith('<') and line.find('>')>1:
   loc=line[1:line.find('>')];fol=loc.partition('.')[0]
  acc=[]
  for c in skip_markup(line+' '):
   if c.isspace() or c in '.,;':
    token=''.join(ch for ch in ''.join(acc).lower() if ch.isalpha())
    if token:yield (fol,loc,token,*splitword(token))
    acc=[]
   else:acc.append(c)
T=list(rows())
freq=Counter(x[4] for x in T)
def stats(seq):
 lookups=sum(x[4] in lex for x in seq)
 missing=Counter(x[4] for x in seq if x[4] not in lex)
 return {'n':len(seq),'lookup':lookups,'miss':len(seq)-lookups,'lookup_pct':round(100*lookups/len(seq),6),
  'lines':len(set(x[1] for x in seq)),'root_types':len(set(x[4] for x in seq)),
  'miss_types':len(missing),'miss_tokens_nonhapax_in_full':sum(n for k,n in missing.items() if freq[k]>1),
  'prefix_bracketed_NONE':sum(x[3]=='[NONE]' for x in seq),'suffix_bracketed_NONE':sum(x[5]=='[NONE]' for x in seq),
  'either_bracketed_NONE':sum('[NONE]' in (x[3],x[5]) for x in seq),
  'most_frequent_missing':missing.most_common(6)}
f,loc,t,p,k,s=T[0]
assert (f,loc,t,p,k,s)==('f1r','f1r.1,@P0','fachys','[NONE]','fachy','s')
assert k not in lex
# Script 03 compares to bare NONE, not the actual bracketed sentinel generated in 01.
u='[UNKNOWN / Hapax: '+k+']'
out={'source':allowed,'matrix_keys':list(matrix),'n_lex':len(lex),
 'first':{'row':list(T[0]),'root_frequency':freq[k],'morph':p+'-'+k+'-'+s,'gloss':'['+p+'+'+u+'+'+s+']','literal':'【'+u+'】'},
 'all':stats(T),'four':stats([x for x in T if x[0] in targets]),
 'by_folio':{f:stats([x for x in T if x[0]==f]) for f in targets},
 'lexicon_unseen_roots':len(set(lex)-set(freq)),
 'literal_prefixes_outside_inventory':sorted({'che','pche','ot','she','da','s'}-firsts),
 'literal_suffixes_outside_inventory':sorted({'dy','ey','dain','al','y'}-lasts)}
print(json.dumps(out,indent=1,ensure_ascii=False))
