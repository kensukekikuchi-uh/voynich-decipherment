#!/usr/bin/env python3
"""Distribution of native glyph 9 / EVA y across locator-anchored written boundaries."""
import argparse
from collections import Counter, defaultdict
from dataclasses import dataclass
from hashlib import sha256
import json
from math import comb
from pathlib import Path
import re

P=Path(__file__).resolve().parent
I=json.loads((P/'sources.json').read_text())
@dataclass(frozen=True)
class Line:
 fol:str
 loc:str
 sec:str
 hand:str
 lang:str
 raw:str
 def chunks(self,mode):
  # IVTFF v2.0 only marks drawing interruptions with <-> and <~>.
  # Do not reuse ASCII | as a sentinel: it is literal in some native v101 words.
  s=re.sub(r'<![^>]*>|<%>|<\$>|<@H=[^>]*>','',self.raw.strip())
  chunks=re.split(r'<[-~]>',s)
  assert all('<' not in C and '>' not in C for C in chunks), (self.loc,self.raw)
  if mode=='join': chunks=[C.replace(',','') for C in chunks]
  pat=r'[.,]+' if mode=='split' else r'[.]+'
  return [[p for p in re.split(pat,chunk) if p] for chunk in chunks]
 @property
 def start(self):
  return re.sub(r'<![^>]*>|<@H=[^>]*>','',self.raw).lstrip().startswith('<%>')
 @property
 def end(self):
  return bool(re.search(r'<\$>\s*\.?\s*$', re.sub(r'<![^>]*>','',self.raw)))
 @property
 def loose_marker_nonlast(self):
  return '<$>' in self.raw and not self.end
 @property
 def band(self):
  if m:=re.match(r'^f(\d+)',self.fol):
   n=int(m[1])
   if 3<=n<=32: return 'early_3_32'
   if 103<=n<=116:return 'late_103_116'
  return 'other'
 @property
 def leaf(self):
  m=re.match(r'^f(\d+)',self.fol)
  return m[0] if m else self.fol

def parse(raw):
 meta={}; same=[]; l=defaultdict(list)
 for r in raw.decode('utf-8-sig').splitlines():
  if h:=re.match(r'^<(f[^,.>]+)>\s*<!([^>]*)>',r):
   v=h[2];meta[h[1]]=dict(re.findall(r'\$([A-Z])=([^\s>]+)',v))
   continue
  m=re.match(r'^<(f[^,.>]+)\.([^,>]+),.(P0|L.)>\s+(\S.*)$',r)
  if not m:continue
  f,k,typ,txt=m.groups()
  Q=meta[f]
  line=Line(f,f'{f}.{k}',Q.get('I','?'),Q.get('H','?'),Q.get('L','?'),txt)
  if typ.startswith('L'):l[f].append(line)
  else:same.append(line)
 assert len({q.loc for q in same})==len(same)
 return same,l

def flags(ls):
 m={}
 key={q.loc:q for q in ls}
 for i,x in enumerate(ls):
  nxt=ls[i+1] if i+1<len(ls) and ls[i+1].fol==x.fol else None
  m[x.loc]=(x.end, bool(x.end and nxt and nxt.start),x.start,x.loose_marker_nonlast)
 return m,key

def dist_hypergeometric(pairs):
 values={0:1.0}
 for n,k,m in pairs:
  if not n or not m: continue
  if n==m: one={k:1.0}
  elif not k: one={0:1.0}
  elif k==n:one={m:1.0}
  else:one={a:comb(k,a)*comb(n-k,m-a)/comb(n,m) for a in range(max(0,m-n+k),min(m,k)+1)}
  z=defaultdict(float)
  for i,a in values.items():
   for j,b in one.items(): z[i+j]+=a*b
  values=z
 return values

def report_uncertain_endpoints(clauses,raw):
 # Assume every presently unreadable marked endpoint is a target (or every one is not).
 n=raw.get('paragraph_marked',0)
 if not n:return None
 k=clauses.get('target',0)
 unknown=raw.get('paragraph_lost_unreadable',0)
 assert clauses.get('n',0)+unknown==n
 return {'marked':n,'observed_target':k,'unknown':unknown,
         'min_all_marked':round(k/n,8),'max_all_marked':round((k+unknown)/n,8)}

def conditional(m,p):
 if not p['para_ends']['n'] or not p['other_ends']['n']:
  return {'outcome':'no_group','matched_para':0}
 match={k:v for k,v in m.items() if v[0] and v[2]}
 q=dist_hypergeometric([(a+c,b+d,a) for a,b,c,d in match.values()])
 seen=sum(v[1] for v in match.values())
 return dict(matched_para=sum(v[0] for v in match.values()),matched_other=sum(v[2] for v in match.values()),
  unmatched_para=p['para_ends']['n']-sum(v[0] for v in match.values()),
  unmatched_other=p['other_ends']['n']-sum(v[2] for v in match.values()),
  strata=len(match),y_paragraph=seen,null_mean=round(sum(i*x for i,x in q.items()),6),
  p_more=round(sum(x for i,x in q.items() if i>=seen),15),
  p_fewer=round(sum(x for i,x in q.items() if i<=seen),15))

def scope_result(lines,labels,flag,mode,eds,ref=False):
 # Distinguish transcriber's own endpoint marks, or use matched ZL locators by declaration.
 allowed=re.compile('[a-z]+' if eds!='GC2a' else '[A-Za-z0-9]+')
 target='9' if eds=='GC2a' else 'y'
 cf='9' if eds=='GC2a' else 'ymnr'
 counts=defaultdict(lambda:defaultdict(Counter))
 marked=[]
 hdr=lambda w:allowed.fullmatch(w) is not None
 geometry=defaultdict(lambda:[0,0,0,0]);conditional_edges=defaultdict(lambda:[0,0,0,0])
 def add(bucket,w,routes):
  for key in routes:
   row=counts[key][bucket];row['n']+=1;row['ends_'+w[-1]]+=1 if w[-1] in cf else 0
 for li in lines:
  r=('all','section:'+li.sec,'hand:'+li.hand,'band:'+li.band)
  B=li.chunks(mode)
  flat=[w for C in B for w in C]
  last=B[-1][-1] if B and B[-1] else ''
  flagrow=flag.get(li.loc)
  is_para=flagrow[0] if flagrow else None
  same_next=flagrow[1] if flagrow else None
  mismatch=flagrow[3] if flagrow else None
  for name in r:counts[name]['raw']['lines']+=1
  if is_para is None:
   for name in r:counts[name]['raw']['no_boundary_reference']+=1
  if mismatch:
   for name in r:counts[name]['raw']['marker_not_at_line_end']+=1
  if is_para:
   for name in r:counts[name]['raw']['paragraph_marked']+=1
  elif is_para is not None and not mismatch:
   for name in r:counts[name]['raw']['other_line']+=1
  for w in flat:
   if hdr(w):add('positions_any',w,r)
  for C in B[:-1]:
   if C and hdr(C[-1]):add('image_break_ends',C[-1],r)
  if not last or not hdr(last):
   for name in r:counts[name]['raw']['illegible_tail']+=1
   if is_para:
    for name in r:counts[name]['raw']['paragraph_lost_unreadable']+=1
   elif is_para is not None and not mismatch:
    for name in r:counts[name]['raw']['other_lost_unreadable']+=1
   continue
  add('ends_all',last,r)
  if is_para is None or mismatch:continue
  label='para_ends' if is_para else 'other_ends';add(label,last,r)
  if is_para:
   if same_next:add('para_and_next_marker',last,r)
   if len(marked)<6:marked.append([li.loc,last,same_next])
  Y=int(last[-1]==target); j=0 if is_para else 2
  g=geometry[li.leaf];g[j]+=1;g[j+1]+=Y
  m=conditional_edges[(li.fol,len(last))];m[j]+=1;m[j+1]+=Y

 for f,seq in labels.items():
  for li in seq:
   for w in [z for row in li.chunks(mode) for z in row]:
    if hdr(w):add('labels',w,('all','section:'+li.sec,'hand:'+li.hand,'band:'+li.band))

 def show(a):
  d={}
  for k,v in a.items(): 
   if k=='raw':d[k]=dict(v);continue
   n=v['n']; q={c:int(v['ends_'+c]) for c in cf}
   d[k]={'n':n,'target':q[target],'rate':round(q[target]/n,8) if n else None,'control_counts':q}
  return d
 def leave_one(a):
  if not a:return None
  A,B,C,D=map(sum,zip(*a.values()))
  x=[(B-b)/(A-q)-(D-d)/(C-c) for q,b,c,d in a.values() if A>q and C>c]
  return {'physical_leaves':len(a),'range_rate_delta':list(map(lambda t:round(t,8),(min(x),max(x)))) if x else None}
 out={name:show(s) for name,s in counts.items()}
 if 'all' not in out:o=defaultdict(Counter)
 else:o=defaultdict(Counter,out['all'])
 return dict(symbol=target,boundary_reference='ZL same locator' if ref else 'edition markers',contexts=out,
             conditional_match=conditional(conditional_edges,o),jackknife=leave_one(geometry),example_marked=marked,
             all_marked_bounds=report_uncertain_endpoints(o['para_ends'],o['raw']))

def main():
 p=argparse.ArgumentParser();p.add_argument('inputs',nargs=4,type=Path);a=p.parse_args()
 raw={}
 for q,fp in zip(I,a.inputs):
  b=fp.read_bytes();actual=sha256(b).hexdigest()
  assert actual==I[q][1],(fp,actual,I[q][1]);raw[q]=b
 D={q:parse(b) for q,b in raw.items()}
 Q={q:flags(line) for q,(line,lbl) in D.items()}
 scopes={}
 for q,(line,lbl) in D.items():
  f,_=Q[q];zl,zld=Q['ZL3b']
  scopes[q]={'native_flag_totals':{'p0':len(line),'end':sum(x[0] for x in f.values()),'begin':sum(x[2] for x in f.values()),'malformed_end':sum(x[3] for x in f.values())},
     'ZL_locator_shared':len(set(f)&set(zl))}
  for mode in ('strict','join','split'):
   od={}
   if any(x[0] for x in f.values()):
    od['native_flags']=scope_result(line,lbl,f,mode,q,False)
   if q!='ZL3b':
    od['ZL_matched_loci']=scope_result(line,lbl,zl,mode,q,True)
    scopes[q]['different_paragraph_marker_in_shared_loci']=sum(f[k][0]!=zl[k][0] for k in f.keys()&zl.keys())
   scopes[q][mode]=od
 bridge={}
 for q,(d,ls) in Q.items():
  # Label locations .2 and .27 are not P0. Use the actual label/paragraph collection for bridge.
  allms={li.loc:li for x in D[q][1].values() for li in x}|ls
  bridge[q]={k:(allms[k].raw,allms[k].chunks('strict')) if k in allms else None for k in ('f2r.8','f88v.2','f99r.27')}
 result=dict(scanned=scopes,glyph_bridges=bridge,source_hashes={k:v[1] for k,v in I.items()})
 print(json.dumps(result,sort_keys=True,indent=1,ensure_ascii=False))
if __name__=='__main__':main()
