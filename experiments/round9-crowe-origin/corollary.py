"""Post-hoc mathematical corollary, not an additional independent test.
If the assigned repeats are intended literally as the same emitted string, what
is forced under ANY fixed EVA-character string homomorphism, allowing nulls?
"""
import itertools, json
from collections import Counter
from pathlib import Path
R=json.loads(Path('results.json').read_text())
out={}
for ed in ['ZL','IT']:
 a=R[ed]['assigned_repeat_slots']['16'][1]
 b=R[ed]['assigned_repeat_slots']['20'][1]
 diff={k:a.count(k)-b.count(k) for k in sorted(set(a+b)) if a.count(k)!=b.count(k)}
 assert a=='oeeoly' and b=='oeey' and diff=={'l':1,'o':1}
 # The same active initial sign is required by the Pisces anchoring premise.
 assert R[ed]['pisces33'][0]=='o' and all(w[0]=='o' for w in R[ed]['pisces_print'])
 assert all(x>=0 for x in diff.values())
 # Independent brute-force demonstration over binary strings (length 0..2), not the proof.
 emissions=['','a','b','aa','ab','ba','bb']
 n=same=active=0
 for k in itertools.product(emissions,repeat=4):
  h=dict(zip('eloy',k))
  emit=lambda s:''.join(h[c] for c in s)
  agree=emit(a)==emit(b)
  assert agree==(h['o']=='' and h['l']=='')
  n+=1;same+=agree;active+=agree and bool(h['o'])
 out[ed]={'lhs':a,'rhs':b,'length_difference_coefficients':diff,
          'finite_sanity':{'maps':n,'equal_output':same,'equal_with_active_o':active}}
 # A digraph erasure is not homomorphic in individual EVA characters.
 def stateful(s):
  return s.replace('ol','').replace('o','A')
 assert stateful(a)==stateful(b) and stateful('o')=='A'
 out[ed]['scope_counterexample']={'delete_digraph_ol_then_replace_o_by_A':[stateful(a),stateful(b)]}
Path('corollary.json').write_text(json.dumps(out,indent=1)+'\n')
print(out)
