"""Independent R63 endpoint extraction, comparison and EVA unit-length sensitivity."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from hashlib import sha256
from itertools import pairwise
from math import comb
from pathlib import Path
import json
import re

SHA='713f256e3061ef8fc9b0e8d9c3799ae4114562922628d05a1928909eefe308f8'
PINS={
 'GC2a':'b09570cb6c993bc2d87134d115e60a978650a8a6495483ddbb1f6005a586096f',
 'ZL3b':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
 'IT2a':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
 'RF1b-e':'e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782',
}
def checked(path,h):
 b=path.read_bytes()
 assert sha256(b).hexdigest()==h,path
 return b

P0=re.compile(r'^<(f[^,.>]+)\.([^,>]+),.P0>\s+(\S.*)$')
EDIT=re.compile(r'<![^>]*>|<@H=[^>]*>')
SYM=re.compile(r'c[ftkp]h|[cs]h|[a-z]')
START='<%>'
END='<$>'

def inputs(payload):
 rows={}
 for ln in payload.decode('utf-8-sig').splitlines():
  if m:=P0.fullmatch(ln):
   f,k,raw=m.groups()
   loc=f,k
   assert loc not in rows
   rows[loc]=EDIT.sub('',raw).strip()
 return rows

def markers(rows):
 indices=list(rows)
 opens={a for a,w in rows.items() if w.startswith(START)}
 ends={a for a,w in rows.items() if re.search(r'<\$>\s*\.?\s*$',w)}
 together={a for a,b in pairwise(indices) if a[0]==b[0] and a in ends and b in opens}
 ill={a for a,w in rows.items() if END in w and a not in ends}
 return {'opens':opens,'ends':ends,'joined':together,'ill':ill}

def chunks(s,comma):
 s=s.replace(START,'').replace(END,'')
 desc=re.split(r'<[-~]>',s)
 assert all('<' not in w and '>' not in w for w in desc)
 opts=[]
 for row in desc:
  if comma=='join': row=row.replace(',','')
  words=[w for w in re.split(r'[.,]+' if comma=='split' else r'[.]+',row) if w]
  opts.append(words)
 return opts

def tail_state(x,code):
 rule=re.compile('[a-z]+' if code!='GC2a' else '[a-zA-Z0-9]+')
 wanted='9' if code=='GC2a' else 'y'
 if rule.fullmatch(x):
  return int(x[-1]==wanted)
 return None

def tests(rows,design,codes,style):
 code=codes
 counts={k:Counter()for k in ('all','early','late','rest')}
 cells={k:defaultdict(Counter)for k in ('raw','eva_glyph_units')}
 bounds={}
 for x,s in rows.items():
  f,k=x
  n=int(re.match(r'^f(\d+)',f)[1])
  r=('all','early' if 3<=n<=32 else 'late' if 103<=n<=116 else 'rest')
  ch=chunks(s,style)
  tail=ch[-1][-1] if ch and ch[-1] else ''
  v=tail_state(tail,code)
  bounds[x]=v
  if x not in design['covered'] or x in design['ill']:
   continue
  in_end=x in design['ends']
  b='end' if in_end else 'other'
  modes=[b]+(['both'] if x in design['joined'] else [])
  for key in r:
   c=counts[key]
   for case in modes:
    c[(case,'total')]+=1
    if v is None:c[(case,'unknown')]+=1
    else:
     c[(case,'known')]+=1
     c[(case,'hit')]+=v
  if v is not None:
   cells['raw'][(f,len(tail))][(b,v)]+=1
   norm=len(tail) if code=='GC2a' else len(SYM.findall(tail))
   cells['eva_glyph_units'][(f,norm)][(b,v)]+=1
 return counts,cells,bounds

def hyper(cells):
 by={}
 for key,sub in cells.items():
  a,b,c,d=(sub[(k,v)] for k,v in [('end',0),('end',1),('other',0),('other',1)])
  if a+b>0 and c+d>0:by[key]=(a+b,c+d,b,d)
 observed=sum(x[2] for x in by.values())
 mean=sum((m*(b+d))/(m+n)for m,n,b,d in by.values())
 prob=[1.0]
 for m,n,b,d in by.values():
  if not m:continue
  N=m+n;K=b+d
  lo,hi=max(0,m-(N-K)),min(m,K)
  d0=comb(N,m)
  step=[(i,comb(K,i)*comb(N-K,m-i)/d0) for i in range(lo,hi+1)]
  next_p=[0.0]*(len(prob)+hi)
  for i,w in enumerate(prob):
   if w:
    for j,q in step:next_p[i+j]+=w*q
  prob=next_p
 assert abs(sum(prob)-1.0)<1e-9
 return (len(by),sum(x[0] for x in by.values()),sum(x[1] for x in by.values()),observed,round(mean,6),round(sum(prob[observed:]),12))

def stat(cnt):
 return tuple((k,cnt[(k,'hit')],cnt[(k,'known')],cnt[(k,'unknown')],cnt[(k,'total')]) for k in ('end','other','both'))

def main():
 a=ArgumentParser()
 a.add_argument('frozen',type=Path)
 a.add_argument('input_paths',nargs=4,type=Path)
 x=a.parse_args()
 lines=checked(x.frozen/'SHA256SUMS',SHA).decode().splitlines()
 assert len(lines)==9
 for l in lines:
  digest,name=l.split(maxsplit=1)
  checked(x.frozen/name,digest)
 print('frozen receipt: 9/9 verified')
 raw={n:inputs(checked(p,h))for (n,h),p in zip(PINS.items(),x.input_paths)}
 M={n:{**markers(rows),'covered':set(rows)} for n,rows in raw.items()}
 for name,fl in M.items():
  print(name,'native marker counts (rows, ends, starts, malformed)',tuple(len(fl[k])for k in ('covered','ends','opens','ill')))
  common=fl['covered']&M['ZL3b']['covered']
  print(name,'shared marked endpoints vs ZL',len((fl['ends']^M['ZL3b']['ends'])&common))
 def agree(p0,p1):
  c=Counter((p0[x],p1[x]) for x in p0.keys()&p1.keys())
  return sorted(c.items(),key=lambda t:str(t[0]))
 high=[]
 main=[]
 for name,R in raw.items():
  for mask in ('own','ZL') if name in ('GC2a','IT2a') else (('own',) if name=='ZL3b' else ('ZL',)):
   ff=M[name if mask=='own' else 'ZL3b']
   for style in ('strict','join','split'):
    c,controls,bounds=tests(R,ff,name,style)
    p,b,n,u,T=stat(c['all'])[0]
    print(name,mask,style,'end/other/both hit eligible unresolved total:',stat(c['all']))
    assert T==n+u
    high.append(((b+u)/T,name,mask,style,b,u,T))
    if style=='strict':
     print(name,mask,'early:',stat(c['early']),'late:',stat(c['late']))
     print(name,mask,'condition strata, eligible end/control, target end, null avg, upper tail by raw/EVA-units:',
             hyper(controls['raw']),hyper(controls['eva_glyph_units']))
     if (name,mask) in {('GC2a','own'),('ZL3b','own'),('IT2a','own'),('RF1b-e','ZL')}:
      main.append((name,b,n,c['all'][('other','hit')],c['all'][('other','known')]))
 print('main edition rates',main)
 assert main==[('GC2a',287,616,1049,2773),('ZL3b',266,570,999,2659),('IT2a',312,696,1195,3185),('RF1b-e',242,554,979,2731)]
 hi=max(r[0]for r in high)
 print('maximal missing-read upper rate',hi,[r[1:] for r in high if r[0]==hi])
 assert abs(hi-358/662)<1e-12
 # Endpoint-agreement cross-check. Never class cases with either unreadable as negative.
 c0,_,t0=tests(raw['GC2a'],M['ZL3b'],'GC2a','strict')
 c1,_,t1=tests(raw['ZL3b'],M['ZL3b'],'ZL3b','strict')
 print('all shared P0 terminal class GC9 vs EVAy (None=unreadable separately)',agree(t0,t1))
 for n in ('GC2a','ZL3b'):
  z=raw[n][('f2r','8')]
  print(n,'f2r.8 P0 one same slot (third)',[q for C in chunks(z,'strict')for q in C][2])
 print('No asserted clause boundaries, sound values, or translated matches enter any count.')
if __name__=='__main__':main()
