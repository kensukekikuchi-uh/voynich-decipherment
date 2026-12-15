"""Always use collapsed output classes. Inverse on admitted spellings only."""
from common import *
base={'a':'a','d':'s','e':'c','i':'i','k':'l','l':'p','n':'n','o':'o','q':'d','r':'r','t':'y','y':'u','m':'k','ch':'ç'}
comp={'ii':'ğ','ee':'g'}
vowels='aiou'
def norm(t):
 # Preserve ç and ğ exactly rather than losing them to normalisation.
 t=unicodedata.normalize('NFC',t).lower().replace('ç','\ue001').replace('ğ','\ue002')
 t=''.join(c for c in unicodedata.normalize('NFD',t) if unicodedata.category(c)[0]!='M')
 t=t.replace('\ue001','ç').replace('\ue002','ğ')
 return t.translate(str.maketrans('eəıfſ','aaips'))
def atomise(w):
 if not re.fullmatch('[a-z]+',w):return None
 units=re.findall('ch|.',w)
 if len(units)<3 or not all(u in base for u in units):return None
 return units
def emit(w,join=True):
 reg='ch|ii|ee|.' if join else 'ch|.'
 mapping={**base,**comp}
 return ''.join(mapping[a]for a in re.findall(reg,w))
def choices(w):
 if not atomise(w):return []
 return list(expand(w))
def expand(w):
 if not w: yield '';return
 for n in (2,1):
  if len(w)<n:continue
  k=w[:n];o=(comp|base).get(k)
  if o:
   for r in expand(w[n:]):yield o+r
def f33(keys,src='ZL'):
 chosen=zl if src=='ZL' else it
 return [agree('f33v.'+str(j))if src=='agreed'else chosen['f33v.'+str(j)] for j in keys]
def corpus_samples():
 k=['f33v.'+str(n)for n in range(4,12)]
 h={f for f,v in pages.items()if '$I=H'in v and (m:=re.fullmatch(r'f(\d+)[rv]\d*',f))and 1<=int(m[1])<=56 and not(33<=int(m[1])<=40)}
 b=[n for n in zl if n.split('.')[0] in h]
 for name,keys in [('f33v',k),('herbal',b)]:
  for mode in ['ZL','agreed']:
   allw=[x for n in keys for x in (zl[n] if mode=='ZL' else agree(n))]
   yield name+'_'+mode,[w for w in allw if atomise(w)],dict(lines=len(keys),faces=len({l.split('.')[0] for l in keys}),all_tokens=len(allw),all_types=len(set(allw)))
if __name__=='__main__':
 for k,w,scope in corpus_samples():print(k,scope,len(w),len(set(w)))
