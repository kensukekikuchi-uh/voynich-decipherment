"""Independent Greek textual counterexamples and controls, not translations."""
from support import *
from inverse import inverse
from decode import FINAL,VALID
from collections import Counter
import unicodedata,csv,random,subprocess,os
ROOT='https://raw.githubusercontent.com/eulogikon/ancient-greek-texts/main/'
FILES={'hte-ab':('grc/aratus-soli-phenomena-hte-ab.grc.md',485,'08e643d882c65c20c4c74e88ac5098d9ee08bd6500541ff1285a730204b9111a'),
       'bww-ao':('grc/hippocrates-sacred-disease-bww-ao.grc.md',594,'6907511492b0b13a6508321f0b7e9f8e39fecb2de604649b7cd92417bf4e691a'),
       'phs-ai':('grc/ptolemy-alexandria-tetrabiblos-phs-ai.grc.md',531,'e4372bedbd239f64ea112d1c4c0af67e7cbd30c76f63c45855988778733bc001'),
       'qmm-dg':('grc/galen-pergamon-natural-faculties-qmm-dg.grc.md',585,'4b9b424a72e7c8ca3a26248db3722e2cf6da4b82d916ef4bca5b5251cb81796d')}
LETTERS='ΑΒΓΔΕΖΗΘΙΚΛΜΝΞΟΠΡΣΤΥΦΧΨΩ'
def needs_k_relax(y):
 return bool(re.search('(?<!Ε)Κ(?!Α)',y))
def check_controls():
 assert {k:g for k,g in RULES.items() if 'Κ' in g}=={'sho':'ΚΑ','c':'ΕΚ'}
 assert all('Κ' not in t for t in FINAL.values())
 assert all(not FINAL.get(k,g).endswith('Λ') for k,g in RULES.items())
 gen=random.Random(20261215)
 plant=[''.join(gen.choices(ALPH,k=1+i%12)) for i in range(1000)]
 for w in plant+list(VALID):
  y=decode(w,True)
  assert not needs_k_relax(y) and not y.endswith('Λ')
  assert inverse(y,True)[0]>0
 assert decode('shok',True)=='ΚΑΙ' and decode('csho',True)=='ΕΚΚΑ'
 # Greek Κ unaccompanied by Ε on the left and Α on the right is impossible
 # in any direct written output. Removing other Κ never removes its Ε or Α.
 for l,r in product(LETTERS+'-',repeat=2):
  s=(l+'Κ'+r).replace('-','')
  if l!='Ε' and r!='Α':
   assert needs_k_relax(s) and inverse(s,True)[0]==0
def words(name):
 rel,off,digest=FILES[name]
 dat=verify(Path(name+'.md'),digest)
 text=dat[off:].decode()
 assert text.startswith('## Text') and text.count('## License and provenance')==1
 body=text.partition('## License and provenance')[0]
 normalized=''.join(c for c in unicodedata.normalize('NFD',body)if unicodedata.category(c)!='Mn').upper()
 xyz=Counter(c for c in normalized if c.isalpha() and c not in LETTERS and not c.isascii())
 # No inferred expansions, numerals, translations or title-keyed hacks.
 return re.findall('['+LETTERS+']+',normalized),xyz
def shuffleGreek(y,b):
 # Demonstrates the direct-output tautology only (not a source shuffle).
 w=y[:-b]
 return w[::-1]+y[-b:]
def greek_controls():
 check_controls()
 results={}
 for name in FILES:
  ws,other=words(name)
  t=Counter(ws)
  cont=total(ws)
  masked1=total(shuffleGreek(y,1) for y in ws)
  masked2=total(shuffleGreek(y,2) for y in ws)
  assert masked1['mono']==cont['mono'] and masked2==cont
  direct=Counter();types=Counter();allk=Counter();inc=Counter()
  first_k=None;first_pass=None
  for y,n in t.items():
   kfail=needs_k_relax(y)
   count1,ex=inverse(y,True)
   if kfail or y.endswith('Λ'):assert count1==0
   if kfail and first_k is None and len(y)>=3:first_k=[y,ws.index(y)+1,n]
   if count1 and first_pass is None and len(y)>=4:first_pass=[y,ws.index(y)+1,n,ex[0]]
   flags={'n':True,'contains_k':'Κ' in y,'k_constraint_fails':kfail,
          'lambda_final':y.endswith('Λ'),'possible_written':count1>0,
          'multiple_possible_written':count1>1,'impossible_written':count1==0,
          'impossible_not_from_K':count1==0 and not kfail,
          'legal_bi_but_impossible':score(y)[1] and not count1}
   direct.update({f:n for f,v in flags.items() if v})
   types.update({f:1 for f,v in flags.items() if v})
   if kfail:allk[y]+=n
   inc.update({(i,c):n for i,c in enumerate(y) if c=='Κ'})
  results[name]={'source':ROOT+FILES[name][0],'length':len(ws),'excluded_alphabetic_non_ascii':other,'first_K_counterexample':first_k,
      'one_generated_witness':first_pass,'most_repeated_K_counterexample':allk.most_common(1),
      'direct_words':direct,'direct_types':types,'actual_endings':cont,'Greek_prefix_reversed_b1':masked1,'Greek_prefix_reversed_b2':masked2,
      'changed_by_Greek_prefix_reversal_b2':sum(y!=shuffleGreek(y,2) for y in ws)}
 return results
if __name__=='__main__':
 st=greek_controls();save('Greek-controls.json',st)
 for name,r in st.items():
  print(name,r['direct_words'],r['actual_endings'],r['first_K_counterexample'],r['one_generated_witness'],r['most_repeated_K_counterexample'])

