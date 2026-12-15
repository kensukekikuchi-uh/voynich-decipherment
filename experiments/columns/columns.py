"""Yale 2002046, f49v, f66r and f76r. Association tests on margin signs.
No plaintext or language assignments. See PROTOCOL.md, README-ja.md.
Only Python >=3.9, numpy. Clean public transcripts (checked by hash) as inputs.
"""
from pathlib import Path
import hashlib,urllib.request,re,csv,json,math,sys
from itertools import permutations
import numpy as np
HERE=Path(__file__).resolve().parent
SHA={'ZL3b-n':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
     'RF1b-er':'eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2',
     'IT2a-n':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
     'GC2a-n':'b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f'}
# Approximate ink centers / main writing heights, in the native Yale vertical crops listed
# below. These are MANUAL readings, not a precision measurement of the acender or baseline.
# Full scan frame (0,0) top left, box=(x,y,w,h), crop_y scaled by 1024/full_height after
# adding y offset. Restrict f76r to the first paragraph carrying isolated margin signs.
GEOM={
 'f49v':dict(oid=1006171,height=3769,box=(620,330,530,2400),
   marks=[137,309,372,470,553,626,705,789,870,993,1089,1192,1260,1397,1497,1580,1660,1745,1822,1886,1956,2024,2115,2204,2265,2353],
   body=[227,314,387,467,554,632,712,803,892,1004,1099,1186,1268,1415,1491,1585,1666,1752,1824,1884,1969,2047,2114,2205,2280,2360],
   side=[309,380,477,575,635],ends=[13,17,26]),
 'f66r':dict(oid=1006192,height=3707,box=(50,220,560,2500),
   marks=[150,211,267,338,406,456,523,567,646,696,778,845,912,1011,1080,1154,1222,1313,1387,1453,1510,1580,1652,1720,1784,1855,1914,1959,2014,2090,2164,2210,2283,2360],
   body=[135,208,272,336,399,451,522,593,655,716,790,850,909,1035,1095,1170,1244,1364,1442,1511,1590,1665,1741,1820,1897,1981,2066,2120,2197,2259,2324,2387],
   side=[140,270,409,580,720,900,1065,1240,1410,1570,1740,1870,2025,2185,2340],ends=[7,13,17,20,32]),
 'f76r':dict(oid=1006210,height=3769,box=(170,300,400,1620),
   marks=[183,298,409,586,749,919,1119,1268,1515],
   body=[16,79,135,188,254,309,365,418,485,545,598,653,709,752,812,864,920,978,1028,1083,1133,1185,1233,1286,1338,1386,1438,1485,1531],
   side=[],ends=[29])}
N=19999
SEED=40820261215
def read(t,folder):
 fn=t+'.txt';path=next((p/fn for p in (folder,HERE.parent,HERE,HERE.parent/'language') if (p/fn).is_file()),HERE/fn)
 if not path.exists():
  req=urllib.request.Request('https://www.voynich.nu/data/'+fn,headers={'User-Agent':'MS408Research/1.0 (public transcription comparison)','Accept':'*/*'})
  with urllib.request.urlopen(req,timeout=90) as f:b=f.read()
  assert hashlib.sha256(b).hexdigest()==SHA[t]
  path.write_bytes(b)
 b=path.read_bytes()
 assert hashlib.sha256(b).hexdigest()==SHA[t],f'Check version: {path}'
 pages={p:{} for p in GEOM}
 for row in b.decode('latin1').splitlines():
  m=re.match(r'<(f49v|f66r|f76r)\.(\d+),.(L0|P0)>\s*(.*)$',row)
  if m:
   p,k,tag,s=m.groups(); pages[p][int(k)]=(tag,s.strip())
 return pages
def clean(s,split=False):
 b=re.sub('<[^>]*>','',s.replace('<->','.'))
 b=re.sub(r'\[([^]:]*):[^]]*\]',r'\1',b).replace('{','').replace('}','').replace("'",'').replace(',','.' if split else '')
 return b
def units(w,mode):
 return tuple(re.findall(r'@\d+;|c[ktpf]h|ch|sh|.' if mode=='group' else r'@\d+;|.',w))
def words(s,mode):
 return tuple(units(w,mode) for w in clean(s,mode=='split').split('.') if w)
def isknown(x):
 return '?' not in ''.join(x)
def geometry(p,loc):
 g=GEOM[p];markers=[k for k,(t,_) in loc.items() if t=='L0' and not (p=='f66r' and k<=15)]
 body=[k for k,(t,_) in loc.items() if t=='P0'][:len(g['body'])]
 assert len(markers)==len(g['marks']) and len(body)==len(g['body'])
 return markers,body
def nearest(A,B,height,limit):
 if not len(A) or not len(B):return {}
 d=np.abs(np.subtract.outer(A,B))*1024./height
 return {a:int(b) for a,b in enumerate(d.argmin(axis=1)) if d[a,b]<=limit and d[:,b].argmin()==a and (d[a]==d[a,b]).sum()==(d[:,b]==d[a,b]).sum()==1}
def pairing(p,loc,side=False,limit=7):
 g=GEOM[p];M,B=geometry(p,loc)
 near=nearest(g['marks'],g['side' if side else 'body'],g['height'],limit)
 if side and p=='f66r':return [(M[a],b+1,0)for a,b in near.items()]
 if p!='f66r':near={a:B.index(k+1)for a,k in enumerate(M)}
 return [(M[a],B[b],int(np.searchsorted(g['ends'],b,side='right')))for a,b in near.items()]
def layout_csv(pages,out):
 records=[];summary={}
 for p,loc in pages.items():
  g=GEOM[p];M,B=geometry(p,loc); byM={m:b for m,b,_ in pairing(p,loc)}
  near=nearest(g['marks'],g['body'],g['height'],7)
  side=nearest(g['marks'],g['side'],g['height'],7)
  summary[p]={'marks':len(M),'body_scope':len(B),'nominal_or_mutual_pairs':len(byM),'within7_mutual':len(near),'mutual_extra_col':len(side),'source_crop':'https://collections.library.yale.edu/iiif/2/%s/%s/full/0/default.jpg'%(g['oid'],','.join(map(str,g['box'])))}
  for col,indices in [('marks',M),('body',B),('side',list(range(1,len(g['side'])+1)))]:
   for i,k in enumerate(indices):
    y=g['box'][1]+g[col][i];mate=byM.get(k) if col=='marks' else None
    if mate:sep=round((g['body'][B.index(mate)]-g[col][i])*1024/g['height'],2)
    else:sep=''
    isnum=col=='side' and p=='f49v'
    records.append([p,col,i+1,(f'{p}.{k}' if not isnum else 'numeral'),(str(k) if isnum else clean(loc[k][1]) if col!='body' else ''),g['oid'],y,round(y*1024/g['height'],2),mate or '',sep,B[near[i]] if col=='marks' and i in near else '',side[i]+1 if col=='marks' and i in side else ''])
 with (out/'geometry.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['folio','column','sequence_position','IVTFF_ZL','column_reading_not_meaning','Yale_OID','approx_full_scan_y','approx_y_at_1024','body_locus_used','dy_1024_body_minus_mark','mutual_body_locus_7px','mutual_side_ordinal_7px']); w.writerows(records)
 return summary
DIRECT=['first_glyph','last_glyph','first_word_final_glyph','in_first_word','in_row','word_start','word_end']
PAIR=['same_first_glyph','same_last_glyph','same_first_word','same_last_word','any_word_overlap','Jaccard_words','neg_abs_glyph_count_diff','neg_abs_word_count_diff']
def features(w):
 return w[0][0],w[-1][-1],w[0][-1],set(w[0]),{x for a in w for x in a},{a[0] for a in w},{a[-1] for a in w}
def direct(m,F):
 if not isknown(m) or len(m)!=1:return [0]*len(DIRECT)
 return [int(m[0]==v)for v in F[:3]]+[int(m[0] in v)for v in F[3:]]
def pair(a,b):
 A,B=({w for w in line if isknown(w)}for line in (a,b)); C=len(A&B)
 def eq(m,n):return int(isknown(m) and m==n)
 return [eq(a[0][0],b[0][0]),eq(a[-1][-1],b[-1][-1]),eq(a[0],b[0]),eq(a[-1],b[-1]),int(C>0),C/max(1,len(A|B)),-abs(sum(map(len,a))-sum(map(len,b))),-abs(len(a)-len(b))]
def summarize(X,names):
 # Row zero is observed. P-values include the observed row, ties counted conservatively.
 mu=X.mean(axis=0);sigma=X.std(axis=0); active=sigma>1e-8
 Z=(X-mu)/np.where(active,sigma,1.)
 mx=Z[:,active].max(axis=1) if active.any() else np.zeros(len(X))
 def rnd(z):return round(float(z),7)
 return {'maxZ_global_p':rnd((mx>=mx[0]-1e-8).mean()),'measures':{k:{'observed':rnd(X[0,i]),'null_mean':rnd(X[1:,i].mean()),'p':rnd((X[:,i]>=X[0,i]-1e-8).mean()),'maxZ_adjusted_p':rnd((mx>=Z[0,i]-1e-8).mean()) if active[i] else 1.0} for i,k in enumerate(names)}}
def rowtest(marks,lines,groups,scheme='para',reps=N,seed=SEED):
 rng=np.random.default_rng(seed);n=len(marks)
 if scheme=='cyclic':P=(np.arange(n)[None,:]+np.arange(n)[:,None])%n
 else:
  P=np.tile(np.arange(n),(reps+1,1));g=np.array(groups if scheme=='para'else [0]*n)
  for val in np.unique(g):
   ix=np.flatnonzero(g==val)
   P[1:,ix]=ix[rng.random((reps,len(ix))).argsort(axis=1)]
 F=list(map(features,lines)); D=np.array([[direct(m,f)for f in F] for m in marks],dtype=float)
 A=np.array([[pair(a,b)for b in lines]for a in lines],float)
 matches=[(i,j)for i,m in enumerate(marks)for j in range(i)if isknown(m) and marks[j]==m]
 X=D[np.arange(n),P].sum(axis=1)
 R=np.zeros((len(P),len(PAIR)))
 for i,j in matches:R+=A[P[:,i],P[:,j]]
 res=summarize(np.column_stack((X,R)),DIRECT+PAIR)
 res.update(rows=n,usable_single_glyphs=sum(len(m)==1 and isknown(m)for m in marks),equal_mark_pairs=len(matches),permutations_including_observed=len(P))
 return res
def motif_test(lines):
 al=np.array(list(permutations(range(6))))
 A=np.array([[pair(a,b)for b in lines[15:21]]for a in lines[8:14]])
 return summarize(A[np.arange(6),al].sum(axis=1),PAIR)
def repeats(marks,seed=SEED,reps=49999):
 # DP scans every pair of start indices. Repeats cannot overlap; '?' positions never match.
 codes={};seq=[codes.setdefault(m,len(codes))if isknown(m)else -i-1 for i,m in enumerate(marks)]
 rng=np.random.default_rng(seed);n=len(seq);r=np.array(seq)
 rngrows=np.argsort(rng.random((reps,n)),axis=1);A=np.vstack([r,r[rngrows]])
 longest=np.zeros(reps+1,dtype=np.int16);hits=[]
 for lag in range(1,n):
  acc=np.zeros(len(A),dtype=np.int16)
  for i in range(n-lag):
   acc=(acc+1)*(A[:,i]==A[:,i+lag]);val=np.minimum(lag,acc)
   np.maximum(longest,val,out=longest)
   if val[0]>0:hits.append((int(val[0]),i-int(val[0])+2,i-int(val[0])+2+lag))
 m=int(longest[0]);p=float((longest>=m).mean())
 return {'max_nonoverlap':m,'start_pairs_1based':[[a,b] for k,a,b in hits if k==m],
         'sequences_including_observed':len(A),'null_mean':round(float(longest[1:].mean()),5),
         'p_upper':round(p,7),'Bonferroni_3pages':round(min(1,3*p),7)}
def prepare(loc,pairs,mode):
 return [units(clean(loc[a][1]),mode)for a,b,g in pairs],[words(loc[b][1],mode)for a,b,g in pairs],[g for a,b,g in pairs]
def main(folder=HERE,out=HERE):
 results={'seed':SEED,'shuffle_reps':N,'transcriptions':{}};folder=Path(folder);out=Path(out)
 for t in SHA:
  print('reading',t,flush=True);pages=read(t,folder);D=results['transcriptions'][t]={}
  if t=='ZL3b-n':results['geometry']=layout_csv(pages,out)
  for p,loc in pages.items():
   M,B=geometry(p,loc);mode='raw' if t=='GC2a-n'else 'group'
   marks=[units(clean(loc[k][1]),mode)for k in M]
   sub=D[p]={'mark_order':[''.join(m)for m in marks],
             'repeats':repeats(marks),'rows':{}}
   if p=='f49v':
    sub['matches_in_fixed_6']=sum(isknown(m) and m==n for m,n in zip(marks[8:14],marks[15:21]))
   paired=pairing(p,loc);m,l,g=prepare(loc,paired,mode)
   sub['rows']['paragraph']=rowtest(m,l,g)
   if p=='f49v':sub['body_alignment_fixed_six']=motif_test(l)
   if t!='ZL3b-n':continue
   for scheme in ('all','cyclic'):
    sub['rows'][scheme]=rowtest(m,l,g,scheme)
   for mode2 in ('raw','split'):
    sub['rows'][mode2]=rowtest(*prepare(loc,paired,mode2))
   sub['rows']['control_known_first']=rowtest([(w[0][0],)for w in l],l,g)
   if p=='f66r':
    for limit in (5,9):
     sub['rows']['mutual'+str(limit)]=rowtest(*prepare(loc,pairing(p,loc,limit=limit),mode))
    sub['rows']['side_words']=rowtest(*prepare(loc,pairing(p,loc,side=True),mode))
 (out/'results.json').write_text(json.dumps(results,ensure_ascii=False,indent=2)+'\n')
 with (out/'tests.csv').open('w',newline='') as f:
  w=csv.writer(f);w.writerow(['transcription','page','test','n','same_mark_pairs','family_p','feature','observed','null_mean','p','maxZ_adj_p'])
  for t,pp in results['transcriptions'].items():
   for p,d in pp.items():
    sets=list(d['rows'].items())
    if p=='f49v':sets.append(('fixed_six',d['body_alignment_fixed_six']))
    for k,v in sets:
     for j,x in v['measures'].items():w.writerow((t,p,k,v.get('rows',6),v.get('equal_mark_pairs',6),v['maxZ_global_p'],j,x['observed'],x['null_mean'],x['p'],x['maxZ_adjusted_p']))
if __name__=='__main__':main(*sys.argv[1:3])
