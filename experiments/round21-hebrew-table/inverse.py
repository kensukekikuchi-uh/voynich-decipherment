"""Ignore spelling of Hebrew HE: necessary inverse letter-class (multiset) criterion."""
from audit import *
from collections import Counter
from functools import lru_cache
def units(h):
 return h.replace('ה','').replace(' ','')
I={}
for k,opts in K.items():
 for t in opts:
  a=units(t);assert len(a)==1
  assert a not in I or I[a]==k
  I[a]=k
def inv(h):return ''.join(I.get(c,'?') for c in units(h))
def shape(s):
 # collapse digraphs and treat compounds as two signs; either order has same multiset
 return re.sub('c([ktpf])h',r'ch\1',s.replace(' ','')).replace('ch','C').replace('sh','S').replace('c','e')
def invcheck(n,v,h):
 x=shape(v)
 # preserve each original sign class, without possible digraphs across boundaries
 y=''.join({'ch':'C','sh':'S'}.get(I.get(c,'?'),I.get(c,'?')) for c in units(h))
 has_unknown=any(c not in set('CSoarslmnty kqpifde'.replace(' ','')) for c in x)
 vx=Counter(x);hy=Counter(y)
 deficits=hy-vx;excess=vx-hy
 compulsory_he=sum(vx[k] for k in 'oCd')
 allowance=sum(vx[k] for k in 'sl')
 actual=h.count('ה')
 return {'source_classes':len(x),'target_classes':len(y),'unmapped_V':has_unknown,'unmapped_H':y.count('?'),'min_HE':compulsory_he,'max_HE':compulsory_he+allowance,'actual_HE':actual,'class_missing':dict(sorted(deficits.items())),'class_extra':dict(sorted(excess.items())),'bag_equal':vx==hy,'bag_lower':max(sum(excess.values()),sum(deficits.values())),'possible_HE':compulsory_he<=actual<=compulsory_he+allowance}
def tabulate():
 data={n:invcheck(n,v,h)for n,f,v,h in pairdoc()}
 assert all('?' not in ''.join(d['class_extra']) and d['bag_equal'] for d in [invcheck('test','otdy dar chdy dar oram','האחרהו רהעם תהרהו רהעם האמעג')])
 for n,f,v,h in pairdoc():
  if dist(v,h,True,True)==0 and 'n' not in v and 'f' not in v:assert data[n]['bag_equal'],n
 # sign of uncertain bench can also be kept wholly outside the tally
 has_compounds={n:bool(re.search('c[tkpf]h|c(?!h)',v))for n,f,v,h in pairdoc()}
 def cat(names):
  N=[data[n]for n in names]
  return dict(n=len(N),equal_class=sum(z['bag_equal']for z in N),equal_class_and_he=sum(z['bag_equal'] and z['possible_HE']for z in N),unknown=sum(z['unmapped_V'] for z in N),
              missing_signs_if_free_order=sum(z['bag_lower'] for z in N if not z['unmapped_V']),nonHE_source_signs=sum(z['source_classes']for z in N if not z['unmapped_V']))
 test=list(data)[2:]
 return {'all_except_calibration':cat(test),'without_compound_or_stray_c':cat([n for n in test if not has_compounds[n]]),'inverse':I,'targets':{w:inv(w) for w in ['בר המג','בר הימג','המג','הימג','האמעג','בר','האחכך כו','תהרהו']},'counts':data}
@lru_cache(None)
def reachable(x,ext=False):
 options=set(a for o in K.values() for a in o)
 if ext:
  options={fold(a) for a in options};x=fold(x)
 ok=[True]
 for i in range(1,len(x)+1):
  ok.append(any(i>=k and ok[i-k] and x[i-k:i] in options for k in [1,2]))
 return ok[-1]
def prepare(s):
 return re.findall('[א-ת]+',plain(re.sub('<[^>]+>',' ',s)))
def contexts():
 out={}
 for k in ['moon','diet','found']:
  verses=obtain('m21'+k+'.json')
  assert all(isinstance(x,list) for x in verses)
  ch=[prepare(' '.join(c))for c in verses];words=[w for c in ch for w in c]
  out[k]={'chapters':len(ch),'word_occ':len(words),'letters':sum(map(len,words)),'exact':sum(map(reachable,words)),'folded':sum(reachable(w,True) for w in words),'independent_chapter_conditions':gapstats([''.join(c)for c in ch])}
 arz=obtain('m21sb.json')[4]
 assert 'בר המג' in ' '.join(prepare(arz))
 out['external']={k:{'ordinary':reachable(k.replace(' ','')),'folded':reachable(k.replace(' ',''),True),'adjacency':gaps(k)}for k in ['פטרסולוא','פטרסיליא','אתרוג','בר המג','בר הימג','המג','הימג','האמעג','אזוב']}
 return out
if __name__=='__main__':
 x=tabulate();save('inverse.json',x)
 print(x['all_except_calibration'],x['without_compound_or_stray_c'],x['counts']['bathing']);print([k for k,v in x['counts'].items() if v['bag_equal']])
 y=contexts();save('controls.json',y)
 for k in ('moon','diet','found'):print(k,y[k])
 print(x['targets'])
