"""Independently scan paragraph beginnings, test the finite unit test, score the plate."""
import re,hashlib,json,os
from pathlib import Path
from collections import Counter
R=Path(os.environ.get("VM_ROOT",Path(__file__).resolve().parent.parent))
for l in ('LOCK','LOCK2'):
 for row in Path(l).read_text().splitlines():
  h,f=row.split()
  assert h==hashlib.sha256(Path(f).read_bytes()).hexdigest()
d=json.load(open('study.json'))
S=d['public'];O=d['results']
p='pch qok qot ol ot oeees sa'.split()
s='chedy cheey cheo ched aiin kaiin'.split()
assert set(S['prefixes'])==set(p) and set(S['stems'])==set(s)
assert not ({'do','che'}&set(s))
assert all(not w['exact_claim']for w in S['targets'].values())
assert S['positive']['positive_pairs']==42
assert S['alternative']['rejoined']=='pchaiind'
assert all(y['rate']<S['reported'][k][2]for ed in O for mode in ('as_code','clean_split','clean_join')for k in S['reported']for y in [O[ed][mode][k]])
full=re.compile('^('+'|'.join(p)+')('+'|'.join(s)+')')
gstart=re.compile('^(?:'+'|'.join(p)+')')
gstem=re.compile('|'.join(s))
lock=re.compile('|'.join(S['locks']))
assert all(full.match(a+b+'z')for a in p for b in s)
summary={}
for ed,expected in [('IT',(205,20,16)),('ZL',(195,22,18))]:
 r=O[ed];q=r['clean_split'];n=0;g=[];eligible=[];seen=0
 fname,sha=r['input'];z=(R/fname).read_bytes()
 assert hashlib.sha256(z).hexdigest()==sha
 for row in z.decode('latin1').splitlines():
  m=re.match(r'<((f\d+[rv])\.\d+),.[P]0>\s*<%>(.*)',row)
  if not m or m[2]not in S['held']:continue
  seen+=1
  t=re.sub(r'<[^>]+>','',re.sub(r'<[-~]>',',',m[3]))
  w=re.split('[.,]',t)[0]
  if not re.fullmatch('[a-z]+',w):continue
  n+=1
  if full.match(w):eligible.append([m[1],w])
  if lock.search(w)or(gstart.match(w)and gstem.search(w)):
   assert w.startswith('pch') and not lock.search(w)
   after=w[3:]
   gs=[a for a in s if a in after]
   if gs:assert gs==['aiin'] and not after.startswith('aiin')
   g.append([m[1],w,gs])
 a=q['initial'];assert n==a['n'] and seen==q['initial_possible']
 assert (n,len(g),sum(not hits for _,_,hits in g))==expected
 assert len(g)==a['class_counts']['G']==q['initial_pch']['class_counts']['G']
 assert not eligible and a['green_detail'].get('some_possible',0)==0
 assert (q['all']['green_detail']['some_possible'],q['all']['green_detail']['reported_fields_ordered'])==(280,279)
 assert not q['pch']['green_detail'].get('some_possible')
 summary[ed]={'headslots':seen,'retained':n,'ordered':eligible,'green_locus_word_stems_after_pch':g}
# Controls: labels of controls only. Disputed label NOT a control or a correctness test.
b=json.load(open('boxes.json'));x=b['rows'];ans=json.load(open('readers.json'))['raw_B']
assert b['plate_sha256']=='c2b6c1bbf462bf717d4f632d2d18cefff0b21b6a640f4071e0de484cff6c1138'
assert len(x)==len(ans)==15 and x[8][:2]==['f104v.1.w1',5]
sel=[(row[2],ans[i])for i,row in enumerate(x)if i!=8]
assert Counter(r[0]for r in sel)=={'a':7,'o':7}
score=Counter('abstain'if c=='?'else 'same'if a==c else 'different'for a,c in sel)
assert score=={'same':12,'abstain':2} and ans[8]=='a'
summary['plate']={'disputed':ans[8],'remaining_controls':score}
print(json.dumps(summary,indent=1))
