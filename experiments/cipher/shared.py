"""Sparsity check on words present in all three EVA transcriptions at the same page + locus.
This is agreement of readings at the locus level, NOT three independent witnesses to an original.
The within-locus intersection preserves the minimum multiplicity, not assumed word alignments.
"""
from budget_ipm import *
s=[{(pg,i):ws for pg,i,t,ws in read(x)} for x in ('ZL','IT','RF')]
rows=[]
for key in sorted(set.intersection(*(set(d)for d in s))):
    q=C.Counter(s[0][key]) & C.Counter(s[1][key]) & C.Counter(s[2][key])
    q.pop('?',None)
    rows.append((*key,'?',list(q.elements())))
print(len(rows),sum(len(r[-1]) for r in rows))
print(bound(rows,tag='shared',storedual=True))

