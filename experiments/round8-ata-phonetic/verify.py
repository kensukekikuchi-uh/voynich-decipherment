"""Check the numerical claims and relocated inputs against frozen references."""
from common import *
from chart import *
if __name__=='__main__':
 a=sources();b=json.load(open('sources.json'))
 assert set(a)==set(b) and all(a[k]['sha256']==b[k]['sha256'] and a[k]['url']==b[k]['url'] for k in a)
 assert len(zl)==3885 and len(it)==3884
 assert set(choices('daiin'))=={'sağn','saiin'}
 assert len(set(base.values())|set(comp.values()))==16
 assert set(vowels)<set(base.values())
 u=json.load(open('readings.json'))
 for actor,t in [('ATA',37),('MBA',30)]:
  z=u[actor+'_ZL_held'];assert (z['total'],z['eligible'],z['ordered'],z['n_ge'])==(76,47,t,1)
  assert sum(z['perm_frequency'].values())==40320
 v=json.load(open('language.json'))
 for k in ('literal_compound','literal_separate','GH_compound','GH_separate'):
  assert v[k]['inv_test']['results']['mean_log2_char']['p_ge']==.0005
  assert v[k]['herbal_ZL']['results']['mean_log2_char']['p_ge']>.49
 result=v['literal_compound']['herbal_ZL']['results']
 assert (result['exact_types'],result['types'],result['tokens'],result['exact_tokens'])==(10,1196,4226,115)
 e=json.load(open('endpoints.json'))['panel']
 assert [k for k in e if e[k]['numerically_stable']=='extended']==list('BFIJ')
 assert [k for k in e if e[k]['numerically_stable']=='similar']==list('CE')
 assert e['D']['all_range'][1]<.70
 print('verified')
