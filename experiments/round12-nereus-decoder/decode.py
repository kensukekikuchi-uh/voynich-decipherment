"""Independent EVA → written Greek output; no inference of Greek words or meaning.
Rules transcribed from C. Papanikolaou (2026), Nereus data v1.1, rule file v2.2,
https://doi.org/10.5281/zenodo.21028499 (CC-BY 4.0, changes documented here).
Accept one lower-case continuous EVA word. Unknowns remain visible; a word
with ? is not an exact match, even when a final rule could cross an unknown.
"""
import re
RULES={
 'shoy':'Ξ','iiir':'Ω','iiin':'ΩΡ','eeey':'ΟΙ',
 'sho':'ΚΑ','iir':'ΩΕ','iin':'ΟΣ','eey':'Η','cfh':'Γ','ckh':'Ψ','cth':'Ξ','cph':'Φ','chy':'Ψ',
 'ay':'Ζ','hy':'ΗΣ','ya':'Ζ','qo':'ΤΑ','sh':'Χ','ch':'Π','in':'ΕΣ','ey':'ΕΙ',
 'c':'ΕΚ',
 'o':'Α','a':'Δ','d':'Υ','e':'Ρ','r':'Ε','i':'Ο','k':'Ι','s':'Ν','p':'Μ','q':'Τ',
 't':'Θ','f':'Β','z':'Ζ','v':'∠','x':"'",'y':'Σ','m':'Η','n':'Ω','g':'ΩΝ','h':'Η',
 'l':'Λ'}
FINAL={'l':'Ν','ay':'ΔΕΣ'}
VALID={'yps':'ΣΜΝ','dain':'ΥΔΕΣ','daiin':'ΥΔΟΣ','daiiin':'ΥΔΩΡ','otol':'ΑΘΑΝ',
       'chol':'ΠΑΝ','dar':'ΥΔΕ','doary':'ΥΑΔΕΣ','dcholday':'ΥΠΑΛΥΔΕΣ',
       'oalcheol':'ΑΔΛΠΡΑΝ','oly':'ΑΛΣ'}
def output(unit,final):
 # The table has no distinct word-initial ay: use nonfinal unless at word end.
 return FINAL.get(unit,RULES[unit]) if final else RULES[unit]
def steps(word,residual_c=False):
 """(offset, consumed string, written output, status). Primary: c as a word only.
 Alternative explicitly permits residual one-character c anywhere outside a
 longer rule. R1/R2 apply to a separate interpretation, NOT to written output.
 """
 if not isinstance(word,str) or not re.fullmatch('[a-z?]+',word):
  raise ValueError('one lower-case word is needed, no punctuation or line breaks')
 i=0
 while i<len(word):
  for j in range(min(len(word),i+4),i,-1):
   unit=word[i:j]
   if unit not in RULES:continue
   if unit=='c' and not residual_c and word!='c':continue
   yield (i,unit,output(unit,j==len(word)),'known')
   i=j
   break
  else:
   yield (i,word[i],'?',('source?' if word[i]=='?' else 'unmapped'))
   i+=1

def decode(word,residual_c=False):
 return ''.join(g for _,_,g,_ in steps(word,residual_c))

def k_positions(word,residual_c=False):
 """R1 candidate sites: Greek K immediately preceded by a multi-EVA
 token and followed by a written Greek vowel. R2: final K preceded by
 Λ/Ρ/Ν; even this necessary condition is unreachable under the table.
 No morphological oracle or deletion; return 0-based output indices.
 """
 seq=list(steps(word,residual_c))
 prev=''
 g=decode(word,residual_c)
 start=0
 r1=[]
 for _,unit,out,_ in seq:
  if out.startswith('Κ') and len(prev)>=2 and start+1<len(g) and g[start+1] in 'ΑΕΗΙΟΥΩ':
   r1.append(start)
  start+=len(out)
  prev=unit
 r2=[len(g)-1] if len(g)>=2 and g[-1]=='Κ' and g[-2] in 'ΛΡΝ' else []
 return r1,r2
def validate():
 assert len(RULES)==43
 for r in (False,True):
  for w,v in VALID.items():
   assert decode(w,r)==v,(w,v,decode(w,r))
 assert decode('c')=='ΕΚ' and decode('ca')=='?Δ' and decode('ca',True)=='ΕΚΔ'
 assert decode('chy')=='Ψ' and decode('chody')=='ΠΑΥΣ'
 assert decode('ayal')=='ΖΔΝ' and decode('ll')=='ΛΝ'
 assert decode('d?in')=='Υ?ΕΣ' and decode('u')=='?'
 assert k_positions('chsho')==([1],[])
 assert not any(t.endswith('Κ') and (len(t)<2 or t[-2] in 'ΛΡΝ') for t in list(RULES.values())+list(FINAL.values()))
 return len(VALID)
if __name__=='__main__':print('passed independent table self-checks:',validate(),'/11; unique rule inputs:',len(RULES))
