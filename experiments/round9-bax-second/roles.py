"""Separate the predeclared guess from Bax's own table. Literal glyph strings only."""
from blind import *
import re
from collections import Counter
def data(ed):
 pages=defaultdict(list);meta={}
 for l in m.tr.source(ed).read_text('latin1').splitlines():
  head=re.match(r'^<(f\d+[rv]\d*)>\s*<! (.*)>',l)
  if head:
   tags=dict(re.findall(r'\$(\w)=([^ >]+)',head[2]));meta[head[1]]=tags.get('H','?')
   continue
  r=re.match(r'^<(f\d+[rv]\d*)\.(\d+),.P0>\s*(.+)$',l)
  if not r:continue
  pg,n,txt=r.groups();assert pg in meta
  over=re.search(r'<@H=([^>]+)>',txt)
  if over:meta[pg]=over[1]
  t=re.sub(r'<![^>]*>|<%>|<\$>|<@H=[^>]*>','',txt).strip().replace('<->','.')
  # Commas and unknown markers are not word separators.
  words=t.split('.');pages[pg].append((f'{pg}.{n}',meta[pg],words))
 return pages
def roles(ed):
 raw=data(ed);gc=ed.startswith('GC')
 a,b,guess,bax=('hoam','hoom','1oy','#oy') if gc else ('koaiin','kooiin','chor','shor')
 assertions={'intended_first':(a,),'observed_first':(b,),'pre_guess_second':(guess,), 'author_second':(bax,), 'pre_guess_pair':(a,guess),'pre_guess_joined':(a+guess,),'author_pair':(a,bax),'observed_pair':(b,bax)}
 groups=defaultdict(lambda:dict(pages=0,p0=0,occ=defaultdict(lambda:Counter())))
 examples=defaultdict(list);by_role=defaultdict(list)
 for pg,lines in raw.items():
  for j,(loc,h,w)in enumerate(lines):
   g=groups[h]
   g['pages']+=int(j==0);g['p0']+=1
   for i in range(len(w)):
    for k,z in assertions.items():
     if tuple(w[i:i+len(z)])!=z:continue
     role='page_first' if i==0 and j==0 else ('line_first' if i==0 else 'inside')
     g['occ'][k][role]+=1
     if k not in ['pre_guess_second','author_second']:examples[k].append([loc,i+1,h,role])
     if pg=='f29v'and j==0 and i<2:by_role[k].append(i+1)
 return {'initial':{pg:raw[pg][0][2][:2]for pg in ['f2v','f3v','f29v']},'f29v_initial_matching_starts':by_role,'templates':assertions,'by_hand':groups,'occurrences':examples}
def work():
 out={e:roles(e)for e in m.ED}
 for ed,a in out.items():
  print(ed, a['initial']['f29v'],[(k,[(t[0],t[3])for t in ts])for k,ts in a['occurrences'].items()if k not in ('pre_guess_second','author_second')])
  assert a['f29v_initial_matching_starts']=={'observed_first':[1],'author_second':[2],'observed_pair':[1]}
  assert [x[0]for x in a['occurrences']['observed_first']if x[3]=='page_first']==['f2v.1','f29v.1']
  assert [x[0]for x in a['occurrences']['intended_first']if x[3]=='page_first']==['f3v.1']
 save(out,'roles.json')
if __name__=='__main__':work()
