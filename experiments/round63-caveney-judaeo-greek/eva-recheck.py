"""Check Caveney's named original groups only; no Greek expansion or guessed key."""
from pathlib import Path
from hashlib import sha256
from html import unescape
from itertools import product
from functools import lru_cache
from collections import Counter
import argparse,json,re

AUTH='e9fa5ba822a36448f974bc44671482b3dd43366e7a46199e4bf04a8ea9f923eb'
PIN={
'ZL3b':'bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc',
'IT2a':'7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5',
'RF1b-e':'e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782'}
ADDR=('f67r1.1','f67r1.2','f67r1.3','f116r.46')
def pin(path,digest):
 b=path.read_bytes();assert sha256(b).hexdigest()==digest,(path,sha256(b).hexdigest());return b
def author(html):
 v=unescape(re.sub(r'<[^<>]*>','',re.sub(r'<br\s*/?>','\n',html,flags=re.I)))
 l=[x.split() for x in v.splitlines()
       if re.search(r'^\s*(?:\[t\]eeodaiin|daiir\s+okeody|ycheo\s+s\s+oeeg)\s+',x)]
 assert len(l)==3,(len(l),l)
 assert [len(r)for r in l]==[8,9,10]
 assert l[1][7]=='key'
 # Short March 28 native example; literal in the public indexed author excerpt.
 l.append('oqokain al sh2ey qokar okaral okey sh1cphhy oteey o okar otydy'.split())
 release=[{'mode':'published anchors only','uncertain_preliminaries':['f67r1.1 initial [t]','f116r.46 sh1 vs sh2 ignored in base-EVA arm']}]
 l[0][0]=l[0][0].replace('[t]','t')
 l[3]=[x.replace('sh1','sh').replace('sh2','sh') for x in l[3]]
 return dict(zip(ADDR,l)),release
def opts(x):
 parts=re.split(r'\[([^][]+)\]',x)
 return sorted(set(''.join(z) for z in product(*[([b]if i%2==0 else b.split(':'))for i,b in enumerate(parts)])))
def choices(s):
 # Keep only source-author alternatives; unknown non-EVA codes are never completed.
 s=re.sub(r'<![^>]*>','',s);s=re.sub(r'<[^>]*>','',s)
 s=s.translate(str.maketrans('','','{}!%'))
 strict=[[w] for w in s.strip().split('.') if w]
 return (strict,[list(v)for o in opts(s) for v in product(*[([b]if i%2==0 else ('','.')) for i,b in enumerate(re.split('(,)',o))])])
def words(s):
 a=s.split('.')
 return [v for v in a if v]
def dist(a,b):
 @lru_cache(None)
 def go(i,j):
  if i==len(a):return (len(b)-j,tuple((None,None,k+1,b[k]) for k in range(j,len(b))))
  if j==len(b):return (len(a)-i,tuple((k+1,a[k],None,None)for k in range(i,len(a))))
  cost,rows=go(i+1,j+1);same=a[i]==b[j]
  pair=(cost+int(not same),rows if same else ((i+1,a[i],j+1,b[j]),)+rows)
  k,rs=go(i+1,j);d=(k+1,((i+1,a[i],None,None),)+rs)
  z,ts=go(i,j+1);ins=(z+1,((None,None,j+1,b[j]),)+ts)
  return min((pair,d,ins),key=lambda x:x[0])
 return go(0,0)
def analyze(raw,want):
 line={}
 narrow=Counter()
 for ln in raw.splitlines():
  m=re.match(r'^<(f[^,>]+),.P0>\s+(.*)$',ln)
  if not m:continue
  k,s=m.groups()
  for w in words(re.sub(r'<[^>]*>','',s)):
   if w in ('key','keo','shey') and k.split('.')[0] not in {'f67r1','f116r'}:narrow[w]+=1
  if k in want:
   assert k not in line,k
   a,v=choices(s);plain=[t[0]for t in a]
   allq=sorted(set(tuple(words(''.join(x)))for x in v))
   k0,d0=dist(want[k],plain)
   lo,best=min((dist(want[k],list(b)) for b in allq),key=lambda x:x[0])
   line[k]={'printed_groups':len(want[k]),'strict_groups':len(plain),'strict_word_edit_distance':k0,
      'strict_mismatched_slots_printed_and_edition':d0,
      'source_alternative_parses':len(allq),'best_word_edit_distance_explicit_source_alts':lo,
      'unmatched_with_explicit_alts':best}
   if k=='f67r1.2':
    line[k]['locator_speech_sword']={'nearby_w6_to_w9':plain[5:9],
      'author_w8':want[k][7], 'w8_all_explicit_parses':sorted({a[7]for a in allq if len(a)==9})}
   if k=='f116r.46':
    line[k]['same_base_shey_at_w3']=(plain[2]=='shey')
 assert set(line)==set(want),line.keys()
 return {'line_results':line,'exact_dotted_forms_other_P0_panels_no_ambiguous_segments':narrow}

def main():
 p=argparse.ArgumentParser();p.add_argument('print_html',type=Path);p.add_argument('zl',type=Path)
 p.add_argument('it',type=Path);p.add_argument('rf',type=Path);a=p.parse_args()
 source,notes=author(pin(a.print_html,AUTH).decode())
 res={ed:analyze(pin(f,PIN[ed]).decode('utf-8-sig'),source)for ed,f in zip(PIN,[a.zl,a.it,a.rf])}
 for e,x in res.items():assert x['line_results']['f67r1.2']['locator_speech_sword']['w8_all_explicit_parses']==['keo'],e
 assert res['IT2a']['line_results']['f116r.46']['strict_word_edit_distance']==1
 assert res['IT2a']['line_results']['f116r.46']['strict_mismatched_slots_printed_and_edition']==((11,'otydy',11,'okydy'),)
 print(json.dumps({'scope_notes':notes,'editions':res},indent=1))
if __name__=='__main__':main()
