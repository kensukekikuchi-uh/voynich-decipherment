#!/usr/bin/env python3
"""Herrmann 2017: finite, permissive reconstruction and fully enumerated within-set null.
Public-key claim? No: article leaves open several readings. Keep all published finite
choices in legend.json, explicitly document our editorial EVA bridge, no value search.
"""
import os,json,re,html,hashlib,math
from pathlib import Path
from collections import defaultdict,Counter
from functools import cache
H=Path(__file__).resolve().parent
D=Path(os.environ.get('VOY_MARG_DATA',H/'inputs'))
get=lambda f:json.loads((H/f).read_text())
save=lambda f,d:(H/f).write_text(json.dumps(d,ensure_ascii=False,indent=1)+'\n')
for lock in ['locked.txt','locked-evidence.txt']:
 for row in (H/lock).read_text().splitlines():
  key,filename=row.split()
  assert hashlib.sha256((H/filename).read_bytes()).hexdigest()==key
legend={k:v[1].split() for k,v in get('legend.json').items()}
T=get('targets.json'); P=get('crops.json'); E=get('evidence.json')
B=dict(line.split() for line in (H/'reader.txt').read_text().splitlines() if line.startswith('X'))
def canon(x,c=True,merge=False):
 x=x.lower().translate(str.maketrans('āēīōūv','aeiouw')).replace('kh','x').replace('sh','š').replace('ch','č')
 x=re.sub('[^a-zčšʔ!]','',x)
 if c:x=re.sub('[aeiou]','',x)
 if merge:x=x.translate(str.maketrans('lpkt','rbgd'))
 return x
def extend(prev,word,t):
 for x in word:
  nxt=[prev[0]+1]
  for j,y in enumerate(t):
   nxt.append(min(prev[j+1]+1,nxt[-1]+1,prev[j]+int(x!=y)))
  prev=nxt
 return prev
def levens(x,t):return extend(list(range(len(t)+1)),x,t)[-1]
def expand(s):
 m=re.search(r'\(([^)]+)\)',s)
 if not m:return (s,)
 return tuple(y for x in m[1].split('/') for y in expand(s[:m.start()]+x+s[m.end():]))
@cache
def graph(x,c,relax):
 L=legend.copy()
 if relax:
  L['in']=L['iin']
  L['r']=L['s']=L['s']+L['r']
 out=[]
 for i,z in enumerate(x):
  if z in ',.':
   out.append([(i+1,('',))]); continue
  g=[]
  for k,v in L.items():
   if x.startswith(k,i):
    forms=set(canon(a,c) for a in v)
    if k=='y' and (i==len(x)-1 or x[i+1] in '.,'):forms.add('')
    g.append((i+len(k),tuple(sorted(forms))))
  if not g:g=[(i+1,('!',))]
  out.append(g)
 return out
@cache
def distance(s,t,c,relax):
 if s=='skip':return 0 # neutral row, no exact match or unique win credit
 t=canon(t,c); ans=10**6
 for x in expand(s):
  rows=[list(range(len(t)+1))]+[[10**6]*(len(t)+1) for i in x]
  for i,g in enumerate(graph(x,c,relax)):
   for j,options in g:
    for a in options:
     rows[j]=list(map(min,rows[j],extend(rows[i],a,t)))
  ans=min(ans,rows[-1][-1])
 return ans
def rank_counts(matrix,ignored=()):
 """Exact CDF of total diagonal score under all permutations of candidate names."""
 n=len(matrix); actual=sum(row[i] for i,row in enumerate(matrix))
 dp=defaultdict(Counter); dp[0][0]=1
 for mask in range((1<<n)-1):
  i=mask.bit_count()
  for j,cost in enumerate(matrix[i]):
   if mask>>j&1:continue
   vals=dp[mask|1<<j]
   for r,k in dp[mask].items():vals[r+cost]+=k
  del dp[mask]
 hist=dp[(1<<n)-1];tot=sum(hist.values()); assert tot==math.factorial(n)
 good=sum(a for k,a in hist.items() if k<=actual)
 winners=[[j for j,s in enumerate(row) if s==min(row)] for row in matrix]
 uniq=[i for i,row in enumerate(winners) if row==[i] and i not in ignored]
 zeros=[i for i,row in enumerate(matrix) if row[i]==0 and i not in ignored]
 return dict(winners=winners,unique=uniq,zero=zeros,exact_unique=sorted(set(zeros)&set(uniq)),
     cost=actual,at_least_as_good=good,permutations=tot,p=good/tot,hist=dict(sorted(hist.items())),matrix=matrix)
def extract(f):
 x=(D/f).read_text(encoding='utf8')
 x=' '.join(html.unescape(re.sub('<[^>]+>','',re.sub(r'<(script|style).*?</\1>','',x,flags=re.I|re.S))).split())
 return re.sub(r'(?:Page|Line): \d+ ','',x).replace('\\','')
def controls():
 s=extract('m13-titbs.html')
 b=s.split('b) Transliteration:')[1].split('c) Transcription:')[0].split()
 r=s.split('c) Transcription:')[1].split('d) German Translation:')[0].split()
 pairs=[(4,4),(6,6),(15,15),(17,17),(18,18),(24,22),(25,24),(32,33),(35,36),(47,51),(57,63),(69,77),(71,79),(86,93)]
 # the written 18th and 19th combine into a single read Iranian place name
 ab=[(''.join(b[i-1:i+(i==18)]),r[j-1]) for i,j in pairs]
 a=extract('m13-ii.html')
 x=a.split('mādagwar ēn dwāzdah kē nām ')[1].split(' kē-šān az')[0].split(' ud ')
 assert len(x)==12 and x[0]=='warrag' and x[-1]=='māhīg'
 x=x[-3:]+x[:-3]
 z=a.split('kē-šān nām padēwar, ')[1].split('. Sentence:')[0].split(', ')
 assert len(z)+1==27
 y=re.findall(r'māh (?:ī )?([^ ,\.]+)',extract('m13-xxii.html').split('Sentence: 30 ')[1].split('Sentence: 31 ')[0])
 assert len(y)==12 and y[0]=='frawardīn' and y[-1]=='spandarmad'
 d={'source_positions_1indexed':pairs,'two_tokens_in_b':[18,19],'TITUS_mansions_by_comma':len(z)+1}
 for merge in (False,True):
  m=[[levens(canon(o,True,merge),canon(t,True,merge))for _,t in ab]for o,_ in ab]
  d['sample_merged' if merge else 'sample']=rank_counts(m)
 for kind,q in [('A',x),('B',y)]:
  ii=[j for j in range(12) if j>=2 and j!=(8 if kind=='A' else 5)]
  d[kind]=rank_counts([[levens(canon(q[i]),canon(T[j][1 if kind=='A' else 2])) for j in ii]for i in ii])
 return d,x,y
def witness_check():
 d=get('transcriptions.json'); raw={}
 for edition,meta in d.items():
  f=meta['source'];paths=[H.parent/f,H.parent/'structure'/f,D/f]
  g=next(p for p in paths if p.is_file())
  assert hashlib.sha256(g.read_bytes()).hexdigest()==meta['sha256'],edition
  raw[edition]=g.read_text(encoding='utf-8',errors='replace')
 def loc(ed,p):
  k=re.search('^<'+re.escape(p)+r',(.*?)>\s*(.*)$',raw[ed],re.M)
  assert k,(ed,p)
  return re.sub('<![^>]+>','',k[2])
 table={}
 for k,(p,z,t,_) in E.items():
  az=loc('ZL',p);at=loc('IT',p); t=t or z
  for ed,word,line in [('ZL',z,az),('IT',t,at)]:
   assert word.rstrip('?') in line,(ed,k,word,line)
  table[k]=[p,az.find(z.rstrip('?')),at.find(t.rstrip('?'))]
 # remaining two transcriptions: evidence of exact repeated string only, not used to choose word sound
 key={}
 for ed in raw:
  key[ed]={}
  for k in ['X04','X05','X11']:
   f=E[k][0].split('.')[0]
   line=loc(ed,E[k][0])
   rows=re.findall(r'(?<![a-z])oteey(?![a-z])',line)
   key[ed][k]=len(rows)
   assert rows==['oteey'],(ed,k)
 return dict(slices=table,repeat_occurrence_at_exact_locus=key)
def analyse():
 w=witness_check()
 ctrl,xx,yy=controls()
 detail={}
 for label in ['ZL','reader','IT','relax','add_at','TITUS']:
  for kind in ['A','B']:
   cut=[(int(v['rowcol'][:-1])-1,k)for k,v in P.items() if v['rowcol'][-1]==kind]
   cut=sorted((i,k)for i,k in cut if i>=2)
   assert len(cut)==9
   ks=[k for _,k in cut]
   s=[B[k] if label=='reader' else (E[k][2] or E[k][1]) if label=='IT' else E[k][1] for k in ks]
   t=[(xx if kind=='A' else yy)[i] if label=='TITUS' else T[i][1 if kind=='A' else 2]+('at' if label=='add_at' and kind=='B' and i==10 else '')for i,k in cut]
   valid=[E[k][0].split('.')[0]==T[i][0] for i,k in cut]
   out=dict(ordered_ids=ks,correct_location=valid)
   for c,name in [(True,'consonant'),(False,'full')]:
    mat=[[distance(a,b,c,label=='relax')for b in t]for a in s]
    v=rank_counts(mat,[i for i,z in enumerate(s)if z=='skip'])
    v['eligible']=[ks[i]for i in v['exact_unique'] if valid[i] and '?' not in s[i]]
    out[name]=v
   detail[label+'_'+kind]=out
 primary=[detail['ZL_'+k]['consonant'] for k in 'AB']
 gate=all(len(d['eligible'])>=5 and d['p']<=.05 for d in primary) and len(ctrl['sample']['unique'])>=7
 return dict(author_example_not_unseen=True,positive=ctrl,observations=w,conditions=detail,proceed_to_f69v=gate)
if __name__=='__main__':
 ans=analyse()
 save('score.json',ans)
 for a in ['sample','sample_merged','A','B']:
  z=ans['positive'][a];print('control',a,len(z['zero']),len(z['unique']),z['cost'],z['p'])
 for k,v in ans['conditions'].items():
  m=v['consonant'];print(k,'full',len(v['full']['zero']),'bare',len(m['zero']),'sole',len(m['unique']),'bare sole',m['eligible'],'cost',m['cost'],'p',m['at_least_as_good'],round(m['p'],6))
 print('proceed_to_f69v',ans['proceed_to_f69v'])

