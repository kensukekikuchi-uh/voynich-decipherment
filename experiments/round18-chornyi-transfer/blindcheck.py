"""Verify independent readings after the author-location lock. No proofreading guesses."""
from evaluate import *
def plain(s):
 return ' '.join(''.join(z for z in s.lower() if z.isalpha() or z.isspace()).split())
def compare():
 proof()
 for row in (D/'READERS').read_text().splitlines():
  h,n=row.split('  ',1);assert c.sha((D/n).read_bytes())==h
 d=c.load();s,where=c.parse(d);key,sk,tr=verify(s)
 p=json.loads((D/'anchor.json').read_text());assert choose(s,key,sk)==p
 assert p['j']==1 and p['span']=='4v:1'
 page,y=where[p['span']];assert (page,y)==(10,206)
 t=next(t for pg,h,t in c.body(d)if pg==page and h==y)
 originals=[s.strip()for s in t.split('/')if any(z.isalpha()for z in s)][:3]
 actual=list(map(c.cons,originals));assert actual==s['4v:1'][:3]
 readers=json.loads((D/'readers.json').read_text())
 shown=readers['shown']
 base=['Сумлінний','студент','заснув']
 assert shown['C']==list(map(c.cons,base))
 assert shown['B']==p['prediction']
 assert shown['A']==[s[1:]+s[:1]for s in shown['B']]
 assert list(map(len,shown['B']))==list(map(len,actual))
 print('Source',page,y,'words',p['words'],'predicted',shown['B'],'target',actual)
 print('identical consonants',sum(a==b for a,b in zip(''.join(shown['B']),''.join(actual))),'of',sum(map(len,actual)))
 print('identical groups',sum(a==b for a,b in zip(shown['B'],actual)),'of',len(actual))
 for j in ('reader_1','reader_2'):
  for letter,trial in shown.items():
   ans=readers[j][letter]
   if ans is None:print(j,letter,'no full proposal');continue
   valid=[c.cons(x)==t for x,t in zip(ans,trial)]
   assert len(valid)==len(ans)==3
   recognized='N/A' if letter=='A' else sum(v and plain(a)==plain(b)for v,a,b in zip(valid,ans,originals if letter=='B'else base))
   print(j,letter,'literal consonants',valid,'matching groups',recognized)
if __name__=='__main__':compare()
