#!/usr/bin/env python3
from collections import Counter
from functools import lru_cache
from hashlib import sha256
from itertools import product
from pathlib import Path
import re
import sys

CORE={'a':('a',),'d':('s',),'q':('z',),'o':('o',),'y':('g',),'i':('t',),'ii':('n',),'iii':('m',),'ch':('er',),'dy':('sen',)}
# Shape sensitivity, not a reconstructed historical alphabet. Author image variants
# may collapse into the same modern EVA code. Unknown stays a separate branch.
BROAD=CORE|{'o':('o','u','v'),'i':('t','l'),'e':('c','e','i','j'),'sh':('fr','eri'),'she':('eric',)}
LOCKED=('f80r','f81r','f82r')
KEYWORDS=('er','eric','zo','zu','sen')
SOURCE={'ZL':'ZL3b-n.txt','IT':'calendar/IT2a-n.txt','RF':'calendar/RF1b-er.txt'}

def parse(p):
 f={n:{} for n in ('f80v',)+LOCKED}
 for ln in p.read_text().splitlines():
  m=re.fullmatch(r'<(f\d+\w+)\.(\d+),[^>]*P0>\s*(.*)',ln)
  if m and m[1] in f:
   assert int(m[2]) not in f[m[1]]
   f[m[1]][int(m[2])]=m[3]
 return f


def words(line,comma):
 # physical interruptions stay boundaries even if general editorial tags are removed.
 line=line.replace('<->',' ').replace('<~>',' ')
 line=re.sub(r'<[^>]*>', '',line)
 line=line.replace(',', ' ' if comma else '')
 return re.findall(r'[^\s.]+',line)


@lru_cache(maxsize=None)
def outputs(word, profile):
 table=CORE if profile=='core' else BROAD
 if not word:return frozenset(('',))
 return frozenset(y+t for k in table if word.startswith(k) for y in table[k] for t in outputs(word[len(k):],profile))


def test():
 assert words('<%>qo,dal<->s.$<~>qo,dy<$>',True)==['qo','dal','s','$','qo','dy']
 assert words('<%>qo,dal<->s.$<~>qo,dy<$>',False)==['qodal','s','$','qody']
 assert outputs('dy','core')==frozenset(('sg','sen'))
 assert outputs('qodal','core')==frozenset()
 assert outputs('qo','broad')==frozenset(('zo','zu','zv'))
 assert outputs('she','broad')==frozenset({'eric',*(k+l for k,l in product(('fr','eri'),('c','e','i','j')))})


def main(argv):
 test(); p=Path(argv[1]); print('SHA256\tversion\thash')
 print_meta=[]; data={}
 for k,n in SOURCE.items():
  ff=p/n; print('TRANSCRIPT',k,sha256(ff.read_bytes()).hexdigest(),sep='\t'); data[k]=parse(ff)
 print('TABLE\tversion\tgroup\tcomma\trows\tall_groups\teligible_simple\tqo_exact\tqo_prefix_bounded\tqo_inside_after_onset\tshe_exact\tshe_prefix_bounded\tshe_inside_after_onset\tdy_exact\tdy_at_end_bound\tch_exact')
 for (v,D),cm in product(data.items(),(False,True)):
  sets=[(f,dict(sorted(D[f].items())[:4])) for f in ('f80v',)+LOCKED]
  assert [len(s) for _,s in sets]==[4,4,4,4]
  sets+=[('held4-all',[t for f,s in sets if f in LOCKED for t in s.items()]),('f80v-all',D['f80v'])]
  for F,S in sets:
   pairs= S.items() if isinstance(S,dict) else S
   rows=[(n,words(ln,cm)) for n,ln in pairs]; allgroups=[t for n,ts in rows for t in ts]; simple=[t for t in allgroups if re.fullmatch(r'[a-z]+',t)];
   print('COUNT',v,F,'split' if cm else 'join',len(rows),len(allgroups),len(simple),*(sum(cond(w) for w in simple) for cond in (lambda w:w=='qo',lambda w:w.startswith('qo') and w!='qo',lambda w:'qo' in w[1:],lambda w:w=='she',lambda w:w.startswith('she') and w!='she',lambda w:'she' in w[1:],lambda w:w=='dy',lambda w:w.endswith('dy') and w!='dy',lambda w:w=='ch')),sep='\t');
   for prof in ('core','broad'):
    generated=[(w,outputs(w,prof)) for w in simple]; passed=[val for _,val in generated if val]; hit={k:sum(k in a for a in passed) for k in KEYWORDS};
    print('COVERAGE',v,F,'split' if cm else 'join',prof,len(passed),sum(len(s)==1 for s in passed),sum(len(s)>1 for s in passed),*(str(x)+':'+str(n) for x,n in hit.items()),sep='\t')
 if len(argv)>2:
  for f in ('f80v',)+LOCKED:
   for n,ln in sorted(data['ZL'][f].items())[:4]:print('ID_WORDS',f'{f}.{n}',','.join(f'{i}:{w}' for i,w in enumerate(words(ln,True),1)),sep='\t')

if __name__=='__main__':main(sys.argv)
