"""Finite face-stratified source mark shuffles. No significance claim."""
from support import *
from decode import FINAL
import random,statistics
def literal(w):
 # Independent fast left-to-right greedy form; validate first repeat by decode.
 i=0;n=len(w);ret=''
 while i<n:
  u=w[i:i+4]
  if u not in RULES:
   u=u[:-1]
   if u not in RULES:
    u=u[:-1]
    if u not in RULES:u=u[:1]
  i+=len(u)
  ret+=FINAL.get(u,RULES[u]) if i==n else RULES[u]
 return ret
def samples(pages,original,b,draw):
 randomizer=random.Random(int(sha256(f'Nereus prefix v1:{b}:{draw}'.encode('utf-8')).hexdigest(),16))
 legal_m=legal_b=changed=unseen=0
 for face,ws in pages.items():
  letters=list(''.join(w[:max(0,len(w)-b)] for w in ws))
  randomizer.shuffle(letters)
  mixed=''.join(letters)
  start=0
  for w in ws:
   nc=max(0,len(w)-b)
   z=mixed[start:start+nc]+w[nc:]
   start+=nc
   changed+=int(w!=z);unseen+=int(z not in original)
   y=literal(z)
   if draw==0:assert y==decode(z,True)
   legal_m+=int(y[-1] in MONO)
   legal_b+=int(y[-1] in VOW or y[-2:] in BI)
  assert start==len(mixed)
 return legal_m,legal_b,changed,unseen
def simulate():
 pages=defaultdict(list)
 for face,w in corpora()['matched']:pages[face].append(w)
 original={w for ws in pages.values() for w in ws}
 n=sum(map(len,pages.values()))
 assert all(literal(w)==decode(w,True) for w in original)
 th=json.loads(Path('bounds.json').read_text())['cases']['matched']['all']['suffix_preserved']
 permutation_data={}
 for b in range(3):
  runs=[samples(pages,original,b,draw)for draw in range(128)]
  brief={k:[min(col),statistics.median(col),max(col)] for k,col in zip(
      ['mono','bi','changed','unseen_among_clear_aligned'],zip(*runs))}
  print(b,n,brief,flush=True)
  blocks=th[str(b)]['bounds']
  for key in ['mono','bi']:
   assert brief[key][0]>=blocks[key+'_min'] and brief[key][2]<=blocks[key+'_max']
  permutation_data[str(b)]={'min_median_max':brief,'draws':runs}
 return {'cases':n,'faces':len(pages),'observed_forms':len(original),'replicates':128,
 'channel_order':['mono','bi','changed','unseen_among_clear_aligned'],'b':permutation_data}
if __name__=='__main__':save('permutations.json',simulate())
