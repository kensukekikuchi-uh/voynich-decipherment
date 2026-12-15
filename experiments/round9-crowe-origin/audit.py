"""Recalculate Crowe 2022 fig.2 and figs.13-15 provenance checks.
Caution: article figures used as the source of claims; no proposed plaintext fitted.
Run from this directory; VM_ROOT should address the experiment root or defaults to parent.
"""
from pathlib import Path
import hashlib, json, csv, os, re, itertools, math
from collections import Counter
import numpy as np

root=Path(os.environ.get('VM_ROOT','..'))
def load(path):return json.loads(Path(path).read_text())
def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()
def normword(word):
 # Literal diplomatic identity only. Never silently normalize or flatten a doubtful reading.
 return word if re.fullmatch('[a-z]+',word) else None
def source(path):
 rows={}
 for row in Path(path).read_text(encoding='latin1').splitlines():
  m=re.match(r'^<(f72v1|f70v2)\.(\d+),[@&]Lz>\s+(?:<![^>]+>)?([^\s<]+)',row)
  if m:rows[(m[1],int(m[2]))]=m[3]
 return rows

def prepare():
 p=[root/'ZL3b-n.txt',root/'structure'/'IT2a-n.txt']
 for path,expected in zip(p,['bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5']):
  assert sha(path)==expected,(str(path),sha(path))
 return {k:source(path) for k,path in zip(['ZL','IT'],p)}

def register(marks,boxes):
 # The points are geometric only. No transcription, readings or word identities are passed.
 src=np.array(marks['f13_2x'],float)
 dst=np.array(marks['yale_0.4_after_crop'],float)/0.4+np.array(marks['yale_crop_origin'])
 def plusones(x):return np.c_[x,np.ones(len(x))]
 def fit(select):
  return np.linalg.lstsq(plusones(src[select]),dst[select],rcond=None)[0]
 allidx=np.arange(len(src))
 full=fit(allidx)
 leave=[fit(allidx[allidx!=i]) for i in allidx]
 errs=[float(np.linalg.norm(np.r_[src[i],1]@leave[i]-dst[i])) for i in allidx]
 center=np.array(marks['yale_native_center'])
 def angle(xy):
  a,b=xy-center
  return math.degrees(math.atan2(b,a))
 def diff(a,b):return (a-b+180)%360-180
 def evaluate(T):
  mapped=plusones(np.array(marks['numbers_f13_2x'],float))@T
  placements={}
  bands={}
  for band,ids,places in [('outer',range(1,14),list(range(2,22))),('inner',range(14,22),list(range(23,33)))]:
   def local(t):
    box=np.array(boxes[str(t)]).reshape(2,2)
    return angle(box.mean(0))
   scores=[]
   for i in range(len(places)):
    assignment=[places[(i+j)%len(places)] for j in range(len(ids))]
    ds=[diff(angle(mapped[num-1]),local(t)) for num,t in zip(ids,assignment)]
    rmse=math.sqrt(sum(d*d for d in ds)/len(ds))
    scores.append((rmse,assignment,ds))
   scores.sort()
   bands[band]={'best_RMS_degrees':round(scores[0][0],4),'next_RMS_degrees':round(scores[1][0],4),
    'runner_up_loci':scores[1][1]}
   for num,t,d in zip(ids,scores[0][1],scores[0][2]):
    placements[num]={'slot':t,'center_index':[round(x,1) for x in mapped[num-1]],
      'box_label':boxes[str(t)],'angle_diff_deg':round(d,3)}
  return placements,bands
 slots,bands=evaluate(full)
 signatures=Counter(tuple(v['slot'] for v in evaluate(t)[0].values()) for t in leave)
 assert len(slots)==21
 return slots,{'affine':full.round(7).tolist(),'loo_RMS_px':round(math.sqrt(np.mean(np.array(errs)**2)),3),
  'loo_max_px':round(max(errs),3),'loo_distinct_assignments':len(signatures),
  'loo_identical_to_full':signatures.get(tuple(v['slot'] for v in slots.values()),0),'bands':bands}

def lev(a,b):
 d=list(range(len(b)+1))
 for i,x in enumerate(a,1):
  e=[i]
  for j,y in enumerate(b,1):
   e.append(min(d[j]+1,e[j-1]+1,d[j-1]+(x!=y)))
  d=e
 return d[-1]

def occurrence(w,pattern):
 if normword(w):return w==pattern
 # If number/position of unclear signs varies arbitrarily, use a deliberately overpermissive wildcard.
 regex=re.sub(r'\[[^]]*\]|\{[^}]*\}|\?','.*',w)
 assert re.fullmatch(r'[a-z.*]+',regex)
 return bool(re.fullmatch(regex,pattern))

def test():
 rows=prepare()
 boxes=load('boxes.json')
 marks=load('points.json')
 slots,geometry=register(marks,boxes)
 with open('answers.csv') as f:
  readings=list(csv.reader(f))[1:]
 byname={key:[reader[i] for reader in readings] for i,key,box in load('packet.json')}
 assert len(byname)==18 and len(readings)==2
 repeat=byname['F15_16'][0]
 assert normword(repeat) and all(x==repeat for n in [16,20] for x in byname[f'F15_{n}'])
 out={'geometry':geometry,'slots':slots,'forced_repeat':repeat}
 for ed,table in rows.items():
  words={n:w for (f,n),w in table.items() if f=='f72v1'}
  assert set(words)==set(range(2,22))|set(range(23,33))
  inner={n:s for n,s in words.items() if n>=23}
  assert all(normword(w) for w in inner.values())
  allpairs=list(itertools.permutations(inner,2))
  costs=[(lev(inner[i],repeat)+lev(inner[j],repeat),i,j) for i,j in allpairs]
  out[ed]={'pisces33':table[('f70v2',33)],'pisces_print':byname['F2'],
    'inner':inner,'inner_unique':len(set(inner.values())),
    'equal_pair_count_ordered':sum(inner[i]==inner[j] for i,j in allpairs),
    'number_ordered_inner_pairs':len(allpairs),
    'exact_outer_or_inner':[n for n,w in words.items() if w==repeat],
    'allow_wildcards_outer_or_inner':[n for n,w in words.items() if occurrence(w,repeat)],
    'best_edit_burden_to_both_without_location':min(t[0] for t in costs),
    'assigned_repeat_slots':{n:[slots[n]['slot'],inner[slots[n]['slot']]] for n in (16,20)}}
  out[ed]['edit_burden_as_placed']=sum(lev(t[1],repeat) for t in out[ed]['assigned_repeat_slots'].values())
  for key,p in slots.items():
   p[ed]=words[p['slot']]
   for fig in ['F14','F15']:
    if f'{fig}_{key}' in byname:p[fig]=byname[f'{fig}_{key}']
  out[ed]['all_30_labels']=words
 for fig in ['F14','F15']:
  ids=sorted(int(name.split('_')[1]) for name in byname if name.startswith(fig+'_'))
  out[fig]={'outer':[i for i in ids if i<=13], 'inner':[i for i in ids if i>13],
    'not_MS408':[i for i in ids if byname[f'{fig}_{i}']==['NON-EVA']*2],
    'identical_definite_reads':[i for i in ids if len(set(byname[f'{fig}_{i}']))==1 and normword(byname[f'{fig}_{i}'][0])],
    'matched_literal_both_editions':[i for i in ids if len(set(byname[f'{fig}_{i}']+[slots[i]['ZL'],slots[i]['IT']]))==1]}
 # Provenance bookkeeping. Names here are the paper’s own labels, not an astronomical crosswalk.
 train=['Leo','Nekkar','Alya','Alchibah','Keid','Keid','Alphecca','Heka','Gemini','Alkes','Alcor','Algol',
 'Mizar','Ankaa','Heka','Acamar','Alkes','Sadr','Lesath','Cursa','Azha','Scheat']
 labelled={2:'Algol',3:'al-Alyah',4:'al-Qaws',6:'al-Baqqar',8:'al-Haq’ah',10:'Azha',13:'al-Qa’id',
           14:'Okda',15:'Alkes',16:'Heka',19:'Hamal',20:'Heka'}
 assert sorted(labelled)==out['F15']['outer']+out['F15']['inner']
 out['literal_name_reuse']={k:v for k,v in labelled.items() if v in train}
 out['training_figure5_common_names']=train
 out['fig15_display_names']=labelled
 return out

if __name__=='__main__':
 result=test()
 Path('results.json').write_text(json.dumps(result,indent=1,ensure_ascii=False)+'\n')
 print('geometry',result['geometry'])
 for n,s in result['slots'].items():print(n,s['slot'],s['ZL'],s['IT'],s.get('F14','-'),s.get('F15','-'))
 for key in ('ZL','IT','F14','F15','literal_name_reuse'):
  print(key,{k:v for k,v in result[key].items() if k not in ('inner','all_30_labels')})

