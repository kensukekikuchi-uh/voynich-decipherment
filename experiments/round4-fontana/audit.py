"""Independent column-wise dynamic programming and bounded sensitivity check.
Retain the actual 87r–86v partial IDs, never insert a new proposed reading.
"""
from source import pages,D
from pathlib import Path
import json,re,functools,hashlib,random,subprocess,collections
# DP column for each fixed target character; no deletion of mandatory gap.
def cost(q,p,bound=None):
 E=9999
 a=[0]
 for c in q:a.append(E if c=='*' else a[-1]+1)
 allstates=[a]
 for y in p:
  b=[a[0]+1]
  for j,c in enumerate(q,1):
   if c=='*':
    b.append(min(a[j-1],a[j]) if bound is None else min(t[j-1]for t in allstates[-bound:]))
   else:b.append(min(a[j-1]+int(c!='?' and c!=y),a[j]+1,b[j-1]+1))
  a=b;allstates.append(b)
 return a[-1]
def qraw(f):
 t=Path(f).read_text().replace('|',' ')
 parts=re.findall(r'\d\d|\*|\?|\s+',t)
 abc=dict(zip(range(1,24),'abcdefghiklmnopqrstuxyz'))
 return ''.join(abc[int(c)]if c.isnumeric() else ' ' if c.isspace()else c for c in parts).strip()
def pattern(w):
 m={};return tuple(m.setdefault(x,len(m)) for x in w)
def cases(pg,n):
 return [(k,i+1,t[i:i+n])for k,t in pg.items()for i in range(len(t)-n+1)]
def summary(a,t):
 return {'below':sum(v<t for v in a),'tied':a.count(t),'target':t,'n':len(a)}
def shape_counts(pg):
 # Printed text, not manuscript glyphs. This establishes false matches conditional on full clean text.
 dic={}
 for nm,manu in [('Omont',pg),('latinControls',controls())]:
  dic[nm]={}
  for n in [1,2,4]:
   a=cases(pg,n); b=cases(manu,n)
   cnt=collections.Counter(pattern(' '.join(q))for _,_,q in b)
   lens=collections.Counter(tuple(map(len,q)) for _,_,q in b)
   hist=collections.Counter();d=1 if nm=='Omont' else 0
   for _,_,q in a:
    hist[cnt[pattern(' '.join(q))]-d]+=1
   dic[nm][n]={'target_windows':len(a),'search_windows':len(b),'wrong_matches_by_lengths':sum(lens[tuple(map(len,q))]-d for _,_,q in a),'wrong_by_pattern':sum(k*v for k,v in hist.items()),'target_with_distractor':len(a)-hist[0],'hist':sorted(hist.items())}
 return dic
def controls():
 import unicodedata as ud
 out={}
 for f in ('phil','vienna'):
  for k,t in json.loads((D/(f+'-lines.json')).read_text()).items():
   norm=[re.sub('[^a-z]','',ud.normalize('NFKD',w).lower().encode('ascii','ignore').decode()).replace('v','u').replace('j','i') for w in ' '.join(t).split()]
   out[k]=[x for x in norm if x]
 return out
if __name__=='__main__':
 subprocess.run(['sha256sum','--check','observed.sha256'],check=True)
 pg=pages()
 dat=json.loads(Path('retrieval.json').read_text())
 checks={'printed_shape_control':shape_counts(pg),'DP':[]}
 for f,n,ix in [('replication-ids.txt',11,('87r',22)),('blind-ids.txt',15,('86v',1))]:
  txt=qraw(f)
  for sep in ['', ' ']:
   mode='with_boundary'if sep else 'joined'
   obj=next(x for x in dat if x['folio']==ix[0] and x['mode']==mode)
   rows=cases(pg,n)
   q=sep.join(txt.split())
   i=next(j for j,t in enumerate(rows) if t[:2]==ix)
   vals=[(k,j,cost(q,sep.join(z))) for k,j,z in rows]
   assert vals==[tuple(v) for v in obj['same_book_all']]
   assert vals[i][-1]==obj['gold']
   rec={'folio':ix[0],'mode':mode,'all_scores_equal':len(vals),'strict':{},'gaps':{}}
   for bound in [1,2,3]:
    b=[cost(q,sep.join(t),bound)for _,_,t in rows];rec['gaps'][str(bound)]=summary(b,b[i])
   # The marks are not silently expanded in the strict test.
   rgb=txt.split();s=rows[i][-1]
   rec['strict']['n_fully_visible_words']=sum(x.isalpha() for x in rgb)
   rec['strict']['n_same_index_same_word_in_aligned_span']=sum(x==y for x,y in zip(rgb,s)) if len(rgb)==len(s) else None
   rec['strict']['n_contiguous_four_word_hits']=sum(1 for k in range(len(rgb)-3)if len(''.join(rgb[k:k+4]))>=15 and any(v==rgb[k:k+4] for _,_,v in cases(pg,4)))
   checks['DP'].append(rec)
 Path('audit.json').write_text(json.dumps(checks,indent=2,sort_keys=True)+'\n')
 print('all exact scores checked',sum(a['all_scores_equal']for a in checks['DP']))

