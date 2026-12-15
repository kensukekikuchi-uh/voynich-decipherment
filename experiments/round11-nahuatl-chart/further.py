import target as t
t.rect.clear()
t.rect.update({'101v4':(178,1706,166,846,724),'89r2end':(161,6650,2590,996,958),'88v2':(161,385,55,937,856)})
with t.concurrent.futures.ThreadPoolExecutor(3)as s:
 rows=dict(zip(t.rect,s.map(t.work,t.rect)))
t.save(rows,'further.json')
print({k:z['sha256'][:8]for k,z in rows.items()})
