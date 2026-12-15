#!/usr/bin/env python3
"""Two-sheet repeated Lf labels: no selection by image content.
Use --freeze to write inventory, omit to recheck; no raw transcript output."""
from pathlib import Path
from collections import Counter, defaultdict
from itertools import combinations
import argparse,re,json,hashlib
SHA={'ZL3b-n.txt':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
     'IT2a-n.txt':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
     'RF1b-e.txt':'e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782'}
SEEN='f88r f99r f99v f100r f101v f102r1 f102r2 f102v2'.split()
def acquire(folder,name):
 paths=[folder/name,folder/'structure'/name]
 p=next((p for p in paths if p.is_file()),None)
 if p is None:raise FileNotFoundError(f"Need https://www.voynich.nu/data/{name} under {folder}")
 b=p.read_bytes();assert hashlib.sha256(b).hexdigest()==SHA[name]
 return b.decode('latin1')
def extract(text):
 sheet={};labels={};p0=Counter();last=None;tracks={};status={};N=0
 for r in text.splitlines():
  hd=re.match(r'^<(f[0-9]+[rv]\d*)>\s+<!',r)
  if hd:
   tags=dict(re.findall(r'\$(\w)=(.)',r));sheet[hd[1]]=tags
  z=re.fullmatch(r'<(f[0-9]+[rv]\d*)\.(\d+),(.)(P0|Lf)>\s*(.*)',r)
  if not z:continue
  f,n,mark,ty,text=z.groups();i=f+'.'+n
  notes=re.findall(r'<!([^>]*)>',text)
  raw=re.sub(r'<![^>]*>|<[%$]>','',text).strip()
  if ty=='P0':
   p0.update(x for x in raw.replace('<->','.').split('.') if re.fullmatch('[a-z]+',x))
   continue
  if i in status:raise ValueError('duplicate locus '+i)
  N+=1;tags=sheet[f]
  assert tags['H']=='1' and tags['I']=='P'
  key=tags['Q']+tags['B']
  tracks[i]=dict(locus=i,panel=f,sheet=key,flags=' '.join(notes),seen=f in SEEN,order=N)
  status[i]='complete'
  if mark=='+':
   status[last]='continued';labels.pop(last,None);status[i]='continuation'
  elif mark!='@' or not re.fullmatch('[a-z]+',raw):
   status[i]='uncertain/non-singleton'
  elif notes and (len(notes)!=1 or not re.fullmatch('[0-9]+[a-z]?',notes[0])):
   status[i]='ambiguous location'
  else:
   labels[i]=raw
  last=i
 return dict(heads=tracks,labels=labels,status=status,p0=p0)
def nsign(s):
 return len(re.findall(r'c[kptf]h|ch|sh|[a-z]',s))
def choose(versions):
 base=versions[0];meta=base['heads'];spots=defaultdict(list);stats=[]
 def common(i):
  vals=[v['labels'].get(i)for v in versions]
  return vals[0] if len(set(vals))==1 else None
 for i in meta:
  w=common(i)
  if not w:continue
  assert len({v['heads'][i]['sheet'] for v in versions})==1
  spots[w].append(i)
 for w,sites in spots.items():
  if len(sites)<2:continue
  reason=[]
  bg=[v['p0'][w] for v in versions]
  counts=[Counter(v['labels'].values())[w]for v in versions]
  if len(w)<4 or nsign(w)<3:reason.append('short')
  if max(bg)>5 or max(counts)>3:reason.append('frequent')
  cross=[(i,j)for i,j in combinations(sites,2) if meta[i]['sheet']!=meta[j]['sheet']]
  if not cross:reason.append('same sheet')
  blind=[]
  for i,j in cross:
   if not meta[j]['seen']:blind.append((i,j))
   elif not meta[i]['seen']:blind.append((j,i))
  if cross and not blind:reason.append('both seen')
  pick=None;foils=[]
  if blind:
   a,b=min(blind,key=lambda z:(meta[z[0]]['order'],-meta[z[1]]['order']))
   pick=[a,b]
   foils=[i for i,mt in meta.items() if mt['panel']==meta[b]['panel'] and i!=b and common(i) and common(i)!=w]
  stats.append(dict(form=w,signs=nsign(w),p0=bg,lf=counts,sites=[meta[i]for i in sites],
   cross=len(cross),unseen=len(blind),primary=not reason,reason=reason,proposed=pick,decoy_slots=foils))
 stats.sort(key=lambda d:(max(d['p0']),-len(d['form']),d['sites'][0]['order']))
 concordant=sum(map(len,spots.values()))
 bysheet=defaultdict(set)
 for mt in meta.values():bysheet[mt['sheet']].add(mt['panel'])
 return dict(lf_loci=[len(v['heads'])for v in versions],admitted_by_file=[len(v['labels'])for v in versions],
   three_agree=concordant,distinct=len(spots),sheets={k:sorted(v)for k,v in bysheet.items()},
   distinct_repeats=len(stats),cross_repeats=sum(bool(d['cross'])for d in stats),
   primary=sum(d['primary']for d in stats),repeats=stats)
def verify():
 demo="""<f88v> <! $Q=O $B=2 $H=1 $I=P>
<f88v.1,@Lf> testum
<f88v.2,@Lf> humma
<f88v.3,@Lf> yyyyy
<f88v.4,@Lf> almma
<f88v.5,+Lf> yyy
<f89r1> <! $Q=O $B=2 $H=1 $I=P>
<f89r1.1,@Lf> humma
<f99r> <! $Q=S $B=1 $H=1 $I=P>
<f99r.1,@Lf> testum
<f99r.2,@Lf> yyyyy
<f99r.3,@Lf> almma"""
 sets=[extract(demo),extract(demo),extract(demo.replace('2,@Lf> yyyyy','2,@Lf> zzzzz'))]
 d=choose(sets)
 assert d['primary']==1 and d['distinct_repeats']==2
 assert any(r['form']=='humma' and r['reason']==['same sheet'] for r in d['repeats'])
 assert next(r for r in d['repeats']if r['primary'])['proposed']==['f99r.1','f88v.1']
 v=extract(demo+'\n<f99r.4,@P0> testum.testum.testum.testum.testum.testum')
 assert not choose([sets[0],sets[2],v])['primary']
 return 'passed'
def main():
 p=argparse.ArgumentParser();p.add_argument('--input',type=Path,default=Path('..'));p.add_argument('--freeze',action='store_true')
 a=p.parse_args();out=choose([extract(acquire(a.input,name)) for name in SHA])
 out['controls']=verify();out['files']=SHA
 target=Path('inventory.json')
 if a.freeze:target.write_text(json.dumps(out,indent=1,sort_keys=True)+'\n')
 else:assert json.loads(target.read_text())==out
 print({k:v for k,v in out.items() if k not in ('files','repeats')})
 for d in out['repeats']:
  print(d['form'],d['p0'],d['lf'],[m['locus']for m in d['sites']],d['reason'],d['proposed'])
 print('sha256',hashlib.sha256(target.read_bytes()).hexdigest())
if __name__=='__main__':main()
