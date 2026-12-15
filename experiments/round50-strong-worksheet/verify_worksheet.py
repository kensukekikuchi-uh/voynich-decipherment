#!/usr/bin/env python3
"""Check Strong Notes PDF83 local constraints; never search for a free reading."""
import csv, hashlib, json, re, sys
from collections import Counter, defaultdict
from pathlib import Path
from itertools import product

DIG={
 'notes':'33424b24695908088293a7a7e21693dd85e5fad394a354e877227e001634121c',
 'image78':'0054f691ac8fddcac324fba6b385f8ad578cd0f2f9879d5498a325bab0310893',
 'ZL':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
 'IT':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
 'CD':'edc18e6de699c50d575925d4f469685ccbbe22c9755b9b8a3b002f83253cbde5',
}
CYCLE='135797531474'
TARGET=('ASKHAM','ASCHAM')
def read(f,t):
 z=Path(f).read_bytes(); assert hashlib.sha256(z).hexdigest()==DIG[t],str(f);return z
def regions(d,f):
 r=re.compile(r'<('+f+r'\.\d+),.P0>\s*(.+)')
 return {m[1]:re.sub(r'<[^>]+>', '',m[2].replace('<->','?')).strip().split('.')
         for l in d.decode('ascii').splitlines() if (m:=r.fullmatch(l))}
def fold(w):
 return w.replace('sh','S')
def obs(rows,br,digit_nominal=False):
 for i,r in enumerate(rows,1):
  sy=r['symbols_neutral' if br=='cautious' else 'pelling_or_modern_gallows']
  ph=r['alphabet_numbers'];pl=r['plain_working_letters'];pos=r['masked_positions_1based']
  mask=[] if digit_nominal or not pos else [int(k) for k in pos.split(',')]
  assert len(sy)==len(ph)==len(pl)
  for j,(a,b,c) in enumerate(zip(sy,ph,pl),1):
   yield i,j,a,b,c,(a!='?' and j not in mask)
def phase_tests(number_stream):
 return [i for i in range(len(CYCLE)) if all(k==CYCLE[(j+i)%len(CYCLE)] for j,k in enumerate(number_stream))]
def check(raw,br,digit_nominal=False):
 src=[x for x in raw if x['set']=='C']; target=[x for x in raw if x['set']=='T']
 pairs=defaultdict(list); ri=defaultdict(set)
 for k,j,a,b,c,score in obs(src,br,digit_nominal):
  if not score:continue
  pairs[b,a].append([k,j,c]);ri[b,c].add(a)
 multi={''.join(k):x for k,x in pairs.items() if len({w[-1] for w in x})>1}
 map1={k:x[0][-1] for k,x in pairs.items() if len({w[-1] for w in x})==1}
 cases=[]
 for k,j,a,b,c,score in obs(target,br,digit_nominal):
  if not score:state='unknown-symbol-or-digit';guess=None
  elif (b,a) in map1:
   guess=map1[b,a];state='match' if guess==c else 'mismatch'
  elif (b,a) in pairs:state='conflict-in-calibration';guess=None
  else:state='no-calibration';guess=None
  cases.append([k,j,a,b,c,guess,state])
 tally=Counter(x[-1] for x in cases)
 groups=defaultdict(list)
 for i,j,a,b,c,g,s in cases: groups[i].append(s)
 return {
    'calibration_readable_cell_instances':sum(len(x) for x in pairs.values()),
    'calibration_unique_pairs':len(map1),
    'calibration_forward_conflicts':multi,
    'calibration_reverse_collisions':{''.join(k):sorted(v) for k,v in ri.items() if len(v)>1},
    'unambiguous_key':{''.join(k):v for k,v in map1.items()},
    'transfer_cells':len(cases),
    'transfer_counts':dict(tally),
    'fully_covered_transfer_groups':sum(all(w in ('match','mismatch') for w in ts) for ts in groups.values()),
    'fully_exact_transfer_groups':sum(all(w=='match' for w in ts) for ts in groups.values()),
    'transfer_rows':cases
 }

def surname(zl,out):
 region=regions(zl,'f93r')
 r=[(l,j,w) for l,s in region.items() for j,w in enumerate(s,1) if re.fullmatch('[a-z]+',w)]
 a=[(l,j,fold(w)) for l,j,w in r if len(fold(w))==6]
 k=out['unambiguous_key']
 counts={'whole_clean_P0_groups':len(r),'classes_6_length':len(a),'phase_windows':len(a)*12}
 complete=[]; per_target={s:[] for s in TARGET}
 for i,j,w in a:
  for s in range(12):
   key=[CYCLE[(s+p)%12]+q for p,q in enumerate(w)]
   if all(x in k for x in key):
    clear=''.join(k[x] for x in key); complete.append([i,j,s,clear])
    if clear in per_target:per_target[clear].append([i,j,s])
 letterset=set(k.values())
 for z in TARGET: per_target[z]={'missing_letters':sorted(set(z)-letterset),'matches':per_target[z]}
 return {**counts,'fully_scoreable_phase_windows':len(complete),'fully_scoreable_unique_locus_count':len({(a,b) for a,b,c,d in complete}),'variants':per_target}

def validate_assets(z,i):
 import fitz
 from PIL import Image
 import io
 p=fitz.open(stream=z,filetype='pdf'); assert len(p)==99
 ip=Image.open(io.BytesIO(i)); assert ip.size==(2793,3761)
 return {'notes_pages_1based':{'Science_1945_reprint':[1,2,3],'folio93_unnumbered_key_table':[72,76],
       'actual_aligned_worksheet':83},'Yale_f78r_id':1006214,'Yale_raw_dims':list(ip.size)}

def main(paths):
 with open(paths[0]) as f: rows=list(csv.DictReader(f,delimiter='\t'))
 z={k:read(f,k) for k,f in zip(DIG,paths[1:])}
 ms={t:regions(z[t],'f78r') for t in ('ZL','IT','CD')}
 c=[x for x in rows if x['set']=='C'];v=[x for x in rows if x['set']=='T']
 for t in ('ZL','IT'):
  for x in c:
   assert ms[t]['f78r.7'][int(x['group_in_p0'])-1]==('dal' if x['group_in_p0']=='5' else 'qokedy')
  for x in v:
   assert fold(ms[t]['f78r.8'][int(x['group_in_p0'])-1])==x['pelling_or_modern_gallows']
 assert ms['CD']['f78r.7'][2:7]==['4OFC89','4OFC89','8AE','4OFC89','4OFC89']
 def phases(r):return ''.join(x['alphabet_numbers'] for x in r)
 shift=phase_tests(phases(c)+'5314'+phases(v));assert len(shift)==1
 cs=phases(c)
 sensitive=[(0,'72'),(18,'49'),(20,'49')]
 opts=[]
 for vals in product(*(v for i,v in sensitive)):
  q=list(cs)
  for (i,_),x in zip(sensitive,vals):q[i]=x
  opts.append([''.join(vals),phase_tests(''.join(q))])
 a=check(rows,'cautious',False); b=check(rows,'cautious',True); e=check(rows,'conditional_gallows',True)
 assert set(a['calibration_forward_conflicts'])=={'3o'}
 assert not e['calibration_reverse_collisions']
 assert Counter(x[-1] for x in a['transfer_rows'])['mismatch']>0
 return {'assets':validate_assets(z['notes'],z['image78']),
   'transcription_agreement_original_5_then_6':{t:{'cal':ms[t]['f78r.7'][2:7],'test':ms[t]['f78r.8'][:6]} for t in ('ZL','IT','CD')},
   'period_best_shape_free_from_fit_offsets_0based':shift,
   'period_calibration_only_mask_ambig_choices':opts,
   'primary':a,'normalized_nominal_digit':b,'conditional_gallows':e,
   'different_folio_coverage_only_no_author_line':surname(z['ZL'],e)}

if __name__=='__main__':
 if len(sys.argv)!=7:sys.exit('verify_worksheet.py worksheet.tsv strong-archive.pdf 1006214.jpg ZL3b-n.txt IT2a-n.txt CD2a-n.txt')
 print(json.dumps(main(sys.argv[1:]),ensure_ascii=False,indent=2))
