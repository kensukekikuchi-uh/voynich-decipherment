"""Independent computation checks: direct 9! enumeration, monotone graph recursion, surface positive."""
from score import *
from itertools import permutations
from collections import Counter
sol=get('score.json')
# Independent edit-path recursion over all optional moves, not row minima accumulation
def alt(x,t,c=True):
 t=canon(t,c); gr=graph(x,c,False)
 @cache
 def walk(i,remaining,j):
  if remaining:
   if j==len(t):return len(remaining)+walk(i,'',j)
   return min(1+walk(i,remaining[1:],j),1+walk(i,remaining,j+1),
              int(remaining[0]!=t[j])+walk(i,remaining[1:],j+1))
  if i==len(x):return len(t)-j
  return min(walk(k,f,j) for k,cand in gr[i]for f in cand)
 return walk(0,'',0)
for kind in 'AB':
 r=sol['conditions']['ZL_'+kind]
 out=r['consonant'];ids=r['ordered_ids'];matrix=out['matrix']
 labels=[T[int(P[k]['rowcol'][:-1])-1][1 if kind=='A' else 2]for k in ids]
 hist=Counter(sum(matrix[i][j]for i,j in enumerate(seq))for seq in permutations(range(9)))
 assert hist==Counter({int(k):v for k,v in out['hist'].items()})
 for case in ['full','consonant']:
  for i,k in enumerate(ids):
   assert [alt(E[k][1],t,case=='consonant') for t in labels]==r[case]['matrix'][i]
 print(kind, '162 phonetic distances and 9! assignments confirmed')
# Marker always costs 1, no free bridge across separators, optional terminal y
assert distance('?','',True,False)==distance('?','x',True,False)==1
assert distance('ee','s',True,False)==0 and distance('e.e','s',True,False)==1
assert distance('ty','m',True,False)==0 and distance('tyt','mm',True,False)==1
assert distance('otear','tīr',True,False)==distance('otear','mihr',True,False)==0
assert distance('oteey','māhig',True,False)==0 and distance('oteey','day',True,False)==1
assert sol['proceed_to_f69v'] is False
print('Unknown, boundaries, disambiguation and gate OK')

