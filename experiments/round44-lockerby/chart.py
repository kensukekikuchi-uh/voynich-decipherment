#!/usr/bin/env python3
"""Faithful typed readings of Patrick Lockerby's 2017 chart_4_data.jpg, rows 2–21.
This source check was added after the fixed independent corpus run. It isn't a new blind test.
Input values in displayed units (percent); rounded and in descending rank. No missing tails guessed.
"""
from math import log2
import json
L=[22.021,20.474,14.609,9.588,6.527,5.565,5.531,5.347,4.3,1.804,1.629,1.121,.729,.472,.273,.012,.006,.006,.003,.003]
D={
 'EVA':[37.246,14.911,14.576,13.949,5.156,3.349,3.114,2.556,1.978,.762,.627,.394,.366,.268,.264,.211,.126,.055,.04,.019],
 'n+r':[37.246,28.525,14.911,5.156,3.349,3.114,2.556,1.978,.762,.627,.394,.366,.268,.264,.211,.126,.055,.04,.019,.017],
 'n+r,l+e':[37.246,28.525,15.305,5.156,3.349,3.114,2.556,1.978,.762,.627,.366,.268,.264,.211,.126,.055,.04,.019,.017,.017],
}
def normalized(a):
 return [k/sum(a) for k in a]
def score(a,b):
 a,b=normalized(a), normalized(b)
 kl=lambda a,b:sum(x*log2(2*x/(x+y)) for x,y in zip(a,b) if x)
 return {'TV':round(sum(abs(x-y)for x,y in zip(a,b))*.5,9),'JSD':round((kl(a,b)+kl(b,a))*.5,9)}
v={'chart_url':'https://science20.com/files/images/chart_4_data.jpg',
   'chart_sha_256':'13336f53ed940fae7baa7503561176e2bb7162a0ba7a814049089ba1fa6b9c51',
   'displayed_percentage_sum':{'Latin':round(sum(L),3)}|{k:round(sum(v),3) for k,v in D.items()},
   'normalized_rank_distances':{k:score(L,v) for k,v in D.items()},
   'native_max_minus_latin_max_displayed_points':round(D['EVA'][0]-L[0],3)}
assert v['normalized_rank_distances']['EVA']['TV'] < v['normalized_rank_distances']['n+r']['TV']
assert v['native_max_minus_latin_max_displayed_points']==15.225
print(json.dumps(v,indent=2,ensure_ascii=False,sort_keys=True))
