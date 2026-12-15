"""Read-back of strict entry conditions; missingness should never be reported as refutation."""
from run import *
if __name__=='__main__':
 for row in ['LOCK','LOCK2']:
  h,n=Path(row).read_text().split();assert h==sha(n)
 r=get('rings.json')
 assert all(r[n]['direct']['n_ge']==2 and r[n]['direct_fisher']==1.0 for n in r)
 for n in ['ZL','IT']:
  assert sum(r[n]['counts'][k]['standalone']for k in moon)==0
  assert [r[n]['counts'][k]['onset']for k in moon]==[0,0,1]
  assert sum(r[n]['counts']['f68r%d.Ls'%i]['onset']for i in (1,2,3))==16
  assert r[n]['broad']['n_ge']==16 and r[n]['same_sheet']['n_ge']==6
 assert max(abs(x['angle_distance_deg'])for x in get('clock_source.json').values())==9.05
 for n,m in [('ZL',5),('IT',4)]:
  for k,exp in [('nominal',m),('stable',m-1)]:
   ans=get('months.json')[n]['scores'][k]
   assert ans['actual']['n']==exp<6
   assert ans['actual']['hits']==0 and ans['actual']['perm_ge']==math.factorial(exp)
   assert ans['actual']['dihedral']==24*[0]
   assert ans['injection']['n_ge_24']==1 and ans['injection']['perm_ge']==1
 print('locked; lunar contrast not selective; distinct monthly form test below minimum sample')
