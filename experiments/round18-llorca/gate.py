"""An independent event/status implementation; non-author code, not executing downloads.

Rule order & parameters based on Apollo Llorca, v3.1.5, CC BY 4.0,
doi:10.5281/zenodo.25174702. No original English gloss is copied.
Changes: report only whether a slot was assigned and which characters hit the final fallback (not counting double-carrier internal consumption).
Do not infer that a slot is a sound, a word or a correct reading.
"""
from functools import lru_cache
import re
from itertools import product
from collections import Counter

PRINT_ALPH="acdefghiklmnopqrsty"
HEAD=('', 'qo','qt','qk','o','y')
GATE=('', 'f','p','t','k','cfh','cph','cth','ckh')
END=('','y','dy','aiin','aiir','ol','or','ar','al','am','om','oly','ory')
BRIDGE=('','ee','oo','eo')
SHORT=set(c+s for c in PRINT_ALPH for s in BRIDGE)
MATH={
 'fachys':('','f','ach','ys'),
 'cheolkeeol':('','ch/k','eol-ee','ol'),
 'qotolkeedy':('qo','t','olk-ee','dy'),
 'qokcholkeolkeolkeedy':('qo','k/ch','olkeolkeolk-ee','dy')}
MSTONE={
 'fachys':(1,'f1r.1'),
 'qotolkeedy':(2029,'f90r1'),
 'okcheolkeedy':(4057,'f76r.13'),
 'olkeeolkeedy':(4463,'f112v'),
 'qotolkeolkeedaiin':(4544,'f115r'),
 'qokcholkeolkeolky':(4869,'f33r-f66v'),
 'qokcholkeolkeolkeedy':(5000,'f103r-f116v')}
LINE="fachys ykal ar ataiin shol shory cthres y kor sholdy".split()
BAD="chedyqotol pftkch kcheolp zzzzz 12345 tata q water oleum balneum terra".split()
# Per the published code's string operations, not a claim regarding standard EVA.
CODE_ALPH=set(PRINT_ALPH+"0148")
TALL=set("pftk")
ONE=set('yods84')
TWO=set('ar or ol al dy'.split())
END_CODE="chedaiin chedar chedol cheody chedy cheol cheor cheod aiin aiir edy ody ey dy ar or ol al ys d y".split()
def validation(w):
 if not re.fullmatch('[a-z0-9]+',w):return "characters"
 if not set(w)<=CODE_ALPH:return "alphabet"
 if any(c.isdigit()for c in w)and w not in ('01','8','4')and w[:2]not in ('4o','01'):return 'number'
 if len(w)==1 and w not in ONE:return "singleton"
 if not set(w)&set("aeiouy01") and w not in ONE:return "no vowel"
 for j,c in enumerate(w):
  if c=='q'and w[j+1:j+2]not in ('o','k','t'):return 'q'
  if c=='h'and not (j and w[j-1]in 'csktpf'):return 'h'
 if any(x==y and x in 'cdfghklmnpqrst'for x,y in zip(w,w[1:])):return 'double'
 if w.startswith(('edy','dy','aiin','aiir','ey','ys'))and w not in TWO:return 'onset'
 if 'qo'in w[1:]or '4o'in w[1:]:return 'internal prefix'
 if w[-1]in 'pfq':return 'terminal'
 if sum(c in TALL for c in w)>2:return 'talls>2'
 if any(a==b==c and a.isalpha()for a,b,c in zip(w,w[1:],w[2:])):return 'triple'
 if not any(v in w for v in ('ee','oo','ii'))and any(w[i:i+2].isalpha()and w[i:i+2]==w[i+2:i+4]for i in range(len(w)-3)):return 'ABAB'
 return None

@lru_cache(None)
def engine(w):
 bad=validation(w)
 if bad:return (bad,(),())
 if w in ONE:return (None,('particle:'+w,),())
 p=''
 for x,k,min_len in [('qo',2,2),('4o',2,2),('qt',1,2),('qk',1,2),('o',1,3),('d',1,3),('sal',3,4),('s',1,3)]:
  if w.startswith(x)and len(w)>=min_len and not (x=='d'and w.startswith('dy'))and not(x=='s'and w.startswith('sh')):
   p=w[:k];break
 begin=len(p)
 ev=['start:'+p]if p else []
 r=w[begin:]
 dbl=r.endswith('ol')and ('ee'in r or 'oo'in r)
 tail=''
 if dbl:
  r=r[:-2];ev.append('paired-carrier')
 else:
  for t in END_CODE:
   if r.endswith(t)and (p or r in TWO or len(r)>len(t)):
    tail=t;r=r[:-len(t)];break
 missed=[]; j=0
 while j<len(r):
  c=r[j];pair=r[j:j+2]
  if c in TALL:ev.append('gate:'+c);j+=1
  elif pair in ('01','ol','al','ee','oo'):
   if not dbl or pair=='al':ev.append('carrier:'+pair)
   j+=2
  elif c in ('e','o')and tail.startswith('e'):ev.append("edge:"+c+'e');j+=1
  elif pair in ('ch','sh','eo'):
   if not dbl:ev.append("core:"+pair)
   j+=2
  else:missed.append((begin+j+1,c));j+=1
 if tail:ev.append('end:'+tail)
 return (None if ev else 'no events',tuple(ev),tuple(missed))
def etrace(w):
 why,ev,missing=engine(w)
 return {"word":w,"accepted":why is None,"reason":why,"events":ev,"unassigned":missing,
         "tall_count":sum(c in TALL for c in w)}
@lru_cache(None)
def mathforms(w):
 """Equation I S3: separately an explicit finite sensitivity, and upper envelope."""
 if not set(w)<=set(PRINT_ALPH):return ()
 out=[]
 for pref in HEAD:
  if not w.startswith(pref):continue
  for tall in GATE:
   z=pref+tall
   if not w.startswith(z):continue
   for end in END:
    m=len(w)-len(end)
    if m<=len(z) or not w.endswith(end):continue
    core=w[len(z):m]
    out.append((pref,tall,core,end))
 return tuple(out)
def labels(w,g):
 B=any(v in w for v in BRIDGE[1:]); N=any(v in w for v in ('ol','8','4','9'))
 return tuple(i for i,v in enumerate((g in ('f','p','t')and not (B or N),g=='k'or N,B),1) if v)
def mathres(w):
 forms=mathforms(w);snug=[t for t in forms if t[2]in SHORT]
 obj=dict(narrow=snug,loose_n=len(forms),loose_routing_sets=sorted(set(labels(w,slot[1])for slot in forms)))
 if w in MATH:
  p,g,c,t=MATH[w];s=re.sub(r'[-/]','',''.join(MATH[w]))
  obj.update(printed=MATH[w],prefix=p in HEAD,gate=g in GATE,terminal=t in END,concatenated=s,same=w==s,
        printed_tuple_in_envelope=tuple(x.replace('-','') for x in MATH[w])in forms)
 return obj
def internal():
 # Fixed visible decomposition traces transcribed independently from the genuine §2 table.
 expected=[
 ['gate:f','core:ch','end:ys'],['gate:k','end:al'],['end:ar'],['gate:t','end:aiin'],
 ['core:sh','end:ol'],['core:sh','end:y'],['gate:t'],['particle:y'],
 ['gate:k','end:or'],['core:sh','carrier:ol','end:dy']]
 for w,exp in zip(LINE,expected,strict=True):
  assert list(engine(w)[1])==exp and engine(w)[0]is None,(w,engine(w),exp)
 assert all(engine(x)[0]for x in BAD)
 assert engine('01')[1]==('carrier:01',)
 assert engine('daiin')[1]==('start:d','end:aiin')
 assert engine('eee')[0]=='triple'
 assert engine('chedy')[1]==('core:ch','end:edy')
 # Every short written word generated independently accepted by enumerator and converse.
 lex=Counter(''.join(t)for t in product(HEAD,GATE,SHORT,END))
 assert sum(lex.values())==len(HEAD)*len(GATE)*len(SHORT)*len(END)
 for w,n in lex.items():
  assert sum(t[2]in SHORT for t in mathforms(w))==n
 return {'prod':sum(lex.values()),'distinct':len(lex),'maxlen':max(map(len,lex))}
