"""Finite letter/subsequence test of the published steps, no supplied missing alphabet."""
import json,os,re,hashlib,collections,itertools
from pathlib import Path
sha=lambda b:hashlib.sha256(b).hexdigest()
A='אבגדהוזחטיכלמנסעפצקרשת'
F=str.maketrans('ךםןףץ','כמנפצ')
def base(word):return word.translate(F)
H=dict(zip(A,A[11:]+A[:11]))
def albam(s):return ''.join(H[ch]for ch in base(s))
def reversed_orientations(q):return sorted({q,q[::-1]})
def source():
 d=json.loads(Path(os.environ.get('VM_FLOR','../fraw/20519275.json')).read_bytes())['data']['attributes']
 assert d['doi']=='10.5281/zenodo.20519275' and d['creators'][0]['name']=='Florentino Piana Neto'
 s=d['descriptions'][0]['description']
 assert sha(s.encode())=='5522a51bbdfaaf57533fff6958a543a2c0436ee6dff3bf8753f6c5e6dd172199'
 M=dict(re.findall(r'\x60([a-z])\x60→([א-ת])',s))
 assert len(M)==7
 PP=re.findall(r'\x60([a-z]+)-\x60',s[s.index('*2.1'):s.index('*2.2')]);assert PP==['qo','ch','sh','o','ai']
 pairs=re.findall(r'([א-ת])=([א-ת])',s)
 assert len(pairs)==11 and {c:d for a,b in pairs for c,d in [(a,b),(b,a)]}==H
 heads=dict(re.findall(r'\x60([a-z]+)\x60\s+[a-zA-Z]+\s+([א-ת]+)',s[s.index('*3.1'):s.index('*3.2')]))
 assert len(heads)==7
 assert 'f89v1' in s and '\x60qotedy\x60 → \x60qo-\x60 + \x60tedy\x60 → Mirror → Albam → *תה*' in s
 return M,PP,heads,{'qotedy':'תה'}
def strip(s,pp):
 p=next((a for a in pp if s.startswith(a)),None)
 return s[len(p):]if p else s
def allstrip(s,pp):
 yield s
 for p in pp:
  if s.startswith(p):yield from allstrip(s[len(p):],pp)
def accept(s,M,z):
 # Each missing position freely emits ANY string (including empty).
 reg=''.join(albam(M[c]) if c in M else '.*'for c in s)
 return [int(bool(re.fullmatch(reg,w))) for w in (base(z),base(z)[::-1])]
def single(s,M,pp,z):
 t=strip(s,pp)
 en=''.join(M.get(c,'?')for c in t)
 fixed=''.join(albam(c)if c!='?'else '?' for c in en)
 variants={w:accept(w,M,z)for w in allstrip(s,pp)}
 # Even ignoring the positions of the holes, all known output characters
 # must be present with those multiplicities.
 deficit=collections.Counter(fixed.replace('?',''))-collections.Counter(base(z))
 return dict(target=z,normal=base(z),stripped=t,mirror=en,albam=fixed,both_orders=reversed_orientations(fixed),
             complete=('?'not in en),forced_deficit=dict(deficit),allowed_both_orders=variants[t],sensitivity=variants,any_allowed=any(any(a) for a in variants.values()))
def verify(M,pp):
 assert len(set(A))==22 and albam(albam(A))==A
 assert albam('ךםןףץ')==albam('כמנפצ')
 # Planted positives selected purely as an alphabet exercise, not Hebrew words.
 assert single('chedy',M,pp,'המז')['allowed_both_orders']==[1,0]
 assert single('shedy',M,pp,'זמה')['allowed_both_orders']==[0,1]
 assert single('qotedy',M,pp,'אבגהמז')['any_allowed']
 # For all short strings prove equivalence by explicit bounded assignment;
 # at target length n, no one hole could use more than n letters.
 for n in range(4):
  for out in itertools.product('מה',repeat=n):
   y=''.join(out);pieces={y[i:j] for i in range(n+1)for j in range(i,n+1)}
   for m in range(4):
    for chs in itertools.product('det',repeat=m):
     seq=''.join(chs)
     ok=any(''.join(v)==y for v in itertools.product(*[pieces if c=='t' else [albam(M[c])]for c in chs]))
     assert ok==bool(accept(seq,M,y)[0])
def main():
 M,pp,U,T=source();verify(M,pp)
 details={w:single(w,M,pp,z) for w,z in {**U,**T}.items()}
 assert details['chedy']['stripped']==details['shedy']['stripped']=='edy'
 for w in ['chedy','shedy','qotedy']:assert details[w]['forced_deficit']
 print(json.dumps({'prefixes':pp,'mirror':M,'pairs':dict(list(H.items())[:11]),'known_images':{k:albam(v)for k,v in M.items()},
 'core_n':len(U),'core_complete':sum(details[w]['complete']for w in U),'core_pass_any':sum(details[w]['any_allowed']for w in U),
 'predicted_n':len(T),'predicted_pass_any':sum(details[w]['any_allowed']for w in T),'results':details},indent=1,ensure_ascii=False))
if __name__=='__main__':main()
