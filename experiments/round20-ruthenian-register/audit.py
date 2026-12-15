"""Account for unsupported source positions, and audit paired language records, no additional readings."""
from power import *
from itertools import product
import random
def prove_model():
 # Compare exact-rational dynamic programming to exhaustive enumeration on a small ambiguous toy dictionary.
 data=[('пер','пар','пер','опор','пан'),('пан','пер','пар','пари','пер'),('пер','пар','пор','пен','пар')]
 runs=[[Word(t,'synthetic','toy',i,'',0,'')for i,t in enumerate(row)]for row in data]
 model=Model(runs)
 for s in product(('ПР','ПН'),repeat=3):
  p,tie,total,base=model.decode(s)
  scored={}
  for a,b,d in product(*model.candidates(s)):
   score=Fraction(model.unigram[a],model.N)
   for u,v in ((a,b),(b,d)):
    score*=(model.pairs[u,v]+10*Fraction(model.unigram[v],model.N))/(model.out[u]+10)
   scored[(a,b,d)]=score
  best=sorted(q for q,v in scored.items()if v==max(scored.values()))
  assert p==best[0]and tie==(len(best)>1)and total==len(scored)
 assert not witness('М')and not witness('ЗЗ')and witness('ЗЖ')is None
 assert witness('ЖЗ')=='iii' and witness('ЗЛ')
def loc(w):return [w[0].place,w[0].ix]
def rowcodes(model,ev,reference):
 allrows=[];joins=[];index=defaultdict(list);charcounts=Counter()
 for w,n in windows(ev):index[forms(w)].append((w,n))
 for w,n in windows(ev):
  y=forms(w);s=sounds(y);unseen=s not in model.signs
  missing=''.join(sorted(set(''.join(s))-ALPHA))
  code=('no:'+missing if missing else 'combination' if not supported(s)else 'ok')
  if unseen:charcounts.update(missing)
  allrows.append([*loc(w),int(unseen),code])
  if not unseen or code!='ok':continue
  p=model.decode(s)[0]
  matches=[(u,b)for u,b in index.get(p,[])if u[0].doc!=w[0].doc]
  if n and len(matches)==1 and matches[0][1]:
   u,b=matches[0]
   joins.append(dict(source=loc(w),other=loc(u),triple_correct=(p==y),same_fourth_consonants=c.cons(n.val)==c.cons(b.val),same_fourth_spelling=n.val==b.val))
 s=reference['summary']
 assert len(allrows)==s['all'] and sum(a[2]for a in allrows)==s['unseen']
 assert sum(a[2]and a[3]=='ok'for a in allrows)==s['reachable']
 assert len(joins)==s['next_possible']and sum(g['same_fourth_consonants']for g in joins)==s['next_true']
 return allrows,joins,charcounts
def crosscheck():
 lock('CHECK');lock('POWER-LOCK');lock('LOCK');lock('INGEST');lock('START')
 prove_model()
 data=corpus();x=json.loads((D/'power.json').read_text())['studies']
 records={};labels={}
 for code in ('P','U','N','U_to_N'):
  model=Model(data[code[0]]['train']);ev=data[code[-1]]['eval']
  records[code],joins,cc=rowcodes(model,ev,x[code])
  labels[code]=dict(unseen_missing_counts_overlapping=cc,joins=joins)
  if code=='U':
   assert sum(j['triple_correct']and j['same_fourth_consonants']for j in joins)==10
   pairs=Counter(tuple(sorted(g[a][0].split('-')[0]for a in ('source','other')))for g in joins if g['triple_correct'])
   assert pairs=={('polotsk__107','polotsk__108'):8,('polotsk__54','polotsk__55'):2}
 traces={name:dict(place=s['first']['place'],start=s['first']['start'],example_codes=[witness(u)for u in s['first']['signs']])for name,s in x.items()if s['first']}
 # Preserve all native candidate positions and no-opportunities via native() and this table.
 _,ms=native();models={z:Model(q['train'])for z,q in data.items()}
 rows=[[t['loc'],t['j'],t['n_new'],*[m.decode(t['prediction'])[2]for m in models.values()]]for t in ms]
 return {'historical':records,'native':rows},dict(audit=labels,synthetic_checks='8 out of 8; exact winning path, ties and product counts',grammar_representable=traces)
def emit(f,obj,indent=1):
 text=json.dumps(obj,ensure_ascii=False,indent=indent,separators=(',',':'))+'\n';p=D/f
 if '--record'in sys.argv:
  with p.open('x')as stream:stream.write(text)
 else:assert p.read_text()==text
 print(f,len(text.encode()),c.sha(text.encode()))
if __name__=='__main__':
 r,m=crosscheck();emit('positions.json',r,None);emit('audit.json',m)
