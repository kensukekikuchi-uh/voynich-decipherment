"""POST HOC: article font words printed as EVA lose distinctions such as i+n versus in.
This deliberately generous diagnostic checks any matching private-glyph tokenization;
it does not replace the locked primary rules.
"""
from analyze import *
from types import FunctionType
@lru_cache(None)
def variants(w):
 if not w:return ('',)
 return tuple(c+suffix for eva_piece,c in R.items()if w.startswith(eva_piece)for suffix in variants(w[len(eva_piece):]))
def direct(g,w):
 # Use the locked function unmodified, replacing the EVA->glyph inverse only at input.
 ns={**Grammar.parses.__globals__,'glyphs':lambda x:x}
 f=FunctionType(Grammar.parses.__code__,ns)
 found=set()
 for gr in variants(w):
  assert eva(gr)==w
  found.update(f(g,gr,0))
 return sorted(found)
def score(pages):
 res={}
 for k in 'AB':
  g=Grammar(pages,k=='B')
  rows=appendices(pages,k)
  out=collections.Counter()
  regained=[]
  for w,s,cla,i in rows:
   q=direct(g,w)
   assert set(g.parses(w))<=set(q)
   out['n']+=1
   out['any']+=bool(q)
   out['rejoins_and_roles']+=any(ordered(g,p)==(s,cla) for p in q)
   if q and not g.parses(w):regained.append(w)
  res[k]={**out,'regained':regained}
  for w in ['otal','otol','otalam','otalsy','otaldam','dam','otaldy']:
   assert direct(g,w)==sorted(g.parses(w))
 return res
if __name__=='__main__':print(json.dumps(score(doc(sys.argv[1])),indent=1))
