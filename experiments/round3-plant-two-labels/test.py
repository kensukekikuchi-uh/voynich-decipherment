#!/usr/bin/env python3
"""Evaluate the three fixed loci, no search over plant names or spellings.
Required input: three public IVTFF transcriptions, see README. Python >=3.10.
Never download or execute any text as code. No full manuscript returned."""
from pathlib import Path
from itertools import product
from fractions import Fraction
import argparse, hashlib, json, re

SHA={'ZL3b-n.txt':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
     'IT2a-n.txt':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
     'RF1b-e.txt':'e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782'}
A='f99r.46'
B='f100r.2'
C='f96v'
Q='f93r f93v f94r f94v f95r1 f95r2 f95v2 f95v1 f96r f96v'.split()
def read(folder,name):
 paths=[folder/name,folder/'structure'/name]
 p=next((p for p in paths if p.is_file()),None)
 if p is None:raise FileNotFoundError(f"Need https://www.voynich.nu/data/{name} under {folder}")
 b=p.read_bytes()
 assert hashlib.sha256(b).hexdigest()==SHA[name]
 return b.decode('latin1')
def tokenize(text,mode):
 # P0 line endings are not words. New picture gap is never silently bridged.
 text=re.sub(r'<![^>]*>|<[%$]>','',text).strip().replace('<->','.')
 if mode=='weak_joined':text=text.replace(',','')
 elif mode=='weak_split':text=text.replace(',','.')
 else:assert mode=='certain'
 # In all versions discard tokens containing alternatives, high codes,
 # nonbasic forms or unreadable characters. No expansion or stem guessing.
 return [x if re.fullmatch('[a-z]+',x) else None for x in re.split(r'\.',text) if x]
def panel(text,mode):
 labs={'f99r':{},'f100r':{}};body={k:[] for k in Q}
 seen,skip=[],{}
 for line in text.splitlines():
  m=re.fullmatch(r'<(f[0-9]+[rv][0-9]*)\.([0-9a-z]+),(.)(..?)>\s*(.*)',line)
  if not m:continue
  f,n,start,typ,v=m.groups();loc=f+'.'+n
  if f in body and typ=='P0':
   body[f].extend(tokenize(v,mode))
  if f not in labs or typ!='Lf':continue
  seen.append(loc);w=tokenize(v,mode)
  # 72 has a second line; 126 is explicitly split in ZL comments.
  # No short halves of either in the comparison set.
  if loc in ['f99r.6','f99r.7','f100r.16','f100r.18'] or start=='+':
   skip[loc]='split label'
  elif len(w)!=1 or w[0] is None:
   skip[loc]='multiple or uncertain'
  else:labs[f][loc]=w[0]
 assert A in labs['f99r'] and B in labs['f100r'] and all(body[k] for k in Q)
 return labs['f99r'],labs['f100r'],body,seen,skip
def distance(a,b):
 old=list(range(len(b)+1))
 for i,x in enumerate(a,1):
  cur=[i]
  for j,y in enumerate(b,1):
   cur.append(min(old[j]+1,cur[-1]+1,old[j-1]+(x!=y)))
  old=cur
 return old[-1]
def pieces(w):
 if not w:return set()
 return {w[i:j] for i in range(len(w)) for j in range(i+1,len(w)+1)}
def comparison(l1,l2,body):
 # Inclusive descriptive rank: how many control pairs have a distance
 # smaller than or equal to the selected pair's, *including* that pair?
 u,v=l1[A],l2[B]
 pq=[(k,l,x,y) for (k,x),(l,y) in product(l1.items(),l2.items())]
 dp={};common={}
 for k,l,x,y in pq:
  dp[k,l]=Fraction(distance(x,y),max(len(x),len(y)))
  common[k,l]=pieces(x)&pieces(y)
 D=dp[A,B];sames=[(k,l) for k,l,x,y in pq if x==y and len(x)>=4]
 out={'target':[u,v],'raw_distance':distance(u,v),'normalized_distance':float(D),
      'max_pair_substring_length':max(map(len,common[A,B]),default=0),
      'n_labels':[len(l1),len(l2)],'n_pairs':len(pq),'closer_pairs':sum(d<D for d in dp.values()),
      'closer_or_tied_pairs':sum(d<=D for d in dp.values()),'exact_label_pairs_4plus':sames,
      'panels':{}}
 for page,words in body.items():
  unique=set(words)-{None}
  segs=set().union(*(pieces(x) for x in unique))
  lens={key:max(map(len,s&segs),default=0) for key,s in common.items()}
  good=[(k,l) for k,l in sames if l1[k] in unique]
  both=[(k,l) for k,l,x,y in pq if x in unique and y in unique]
  out['panels'][page]={
    'valid_words':sum(bool(x) for x in words),'unique_words':len(unique),
    'word_target_counts':[words.count(u),words.count(v)],
    'is_target_threeway':(A,B) in good,'first_word_matches':[words[0]==u,words[0]==v],
    'any_threeway':len(good),'both_labels_present_pairs':len(both),
    'max_threeway_substring':lens[A,B],
    'other_or_equal_substring_pairs':sum(z>=lens[A,B] for z in lens.values()),
    'strictly_longer_substring_pairs':sum(z>lens[A,B] for z in lens.values())}
 return out
def run(folder,name,mode):
 raw=read(folder,name);l,r,b,seen,skip=panel(raw,mode)
 result=comparison(l,r,b)
 result['seen_and_excluded']=[len(seen),len(skip)]
 result['excluded_loci']=skip
 return result
def controls():
 # Controls include a picture gap, IVTFF paragraph tags, an uncertain gap, a
 # genuine four-plus positive, a one-letter corruption, and a broken locus.
 assert tokenize('<%>aaaa.bbb<->ccc,ddd<$>','certain')==['aaaa','bbb',None]
 assert tokenize('<%>aaaa.bbb<->ccc,ddd<$>','weak_joined')[-1]=='cccddd'
 assert tokenize('<%>aaaa.bbb<->ccc,ddd<$>','weak_split')[-2:]==['ccc','ddd']
 assert tokenize('<!94b>foo[?:a]','certain')==[None]
 assert distance('ygar','ygar')==0 and distance('ygar','ygarx')==1
 template='<f99r.46,@Lf> <!94b>xyzar\n<f100r.2,@Lf> <!116>xyzar\n'
 sample=template+'\n'.join('<'+f+'.1,@P0> <%>first<->xyzar.something<$>' for f in Q)
 def check(d):
  return comparison(*panel(d,'certain')[:3])['panels'][C]
 assert check(sample)['is_target_threeway'] and not any(check(sample)['first_word_matches'])
 negative=check(sample.replace('<!116>xyzar','<!116>xyzab'))
 assert not negative['is_target_threeway'] and negative['max_threeway_substring']==4
 assert not check(sample.replace('first<->xyzar','first<->abcd'))['is_target_threeway']
 return 'passed'
def main():
 p=argparse.ArgumentParser()
 p.add_argument('--input',type=Path,default=Path('..'))
 p.add_argument('--write',action='store_true')
 args=p.parse_args()
 out={'synthetic_controls':controls(),'input_sha256':SHA,'results':{}}
 for name in SHA:
  out['results'][name]={}
  for mode in ['certain','weak_joined','weak_split']:
   v=run(args.input,name,mode);out['results'][name][mode]=v
   print(name,mode,{k:v[k] for k in ('target','n_pairs','closer_pairs','closer_or_tied_pairs','exact_label_pairs_4plus')})
   if mode=='certain':
    print('raw, norm, shared',v['raw_distance'],v['normalized_distance'],v['max_pair_substring_length'],v['n_labels'])
    print(C,v['panels'][C])
 dest=Path('results.json')
 if args.write:dest.write_text(json.dumps(out,sort_keys=True,indent=1)+'\n')
 else:
  assert json.loads(json.dumps(out))==json.loads(dest.read_text())
  print('matched all outputs')
if __name__=='__main__':main()
