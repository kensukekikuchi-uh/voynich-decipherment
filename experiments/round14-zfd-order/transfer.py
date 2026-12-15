"""Static replication of two explicitly distinct Croatian-character rules, not recipe gloss generation."""
from gate import *
import os,ast
from collections import defaultdict
from functools import cache
base=Path(os.environ.get('VM_ROOT',Path(__file__).resolve().parent.parent))
lsi=Path(os.environ.get('LSI',base.parent/'voy_language/burgos/LSI_ivtff_0d.txt'))
eye=Path(os.environ.get('EYE','../vleg/Spano.pdf'))
edns={'LSI':(lsi,'3f3f2af18cde10efe75c582f49b07b651c3397022fcbfa5854fecc424c121afa'),
 'IT':(base/'structure/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
 'ZL':(base/'ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc')}
def table(file,names):
 # Static literal expressions only. No executing downloaded source code.
 nodes=ast.parse(Path(file).read_text()).body
 out={n.targets[0].id:ast.literal_eval(n.value) for n in nodes if isinstance(n,ast.Assign)and
        len(n.targets)==1 and isinstance(n.targets[0],ast.Name)and n.targets[0].id in names}
 assert set(out)==set(names)
 return out
def greedy(w,rules):
 s=''
 while w:
  for a,b in rules:
   if w.startswith(a):
    s+=b;w=w[len(a):];break
  else:s+=w[0];w=w[1:]
 return s
def build():
 a=table('decoder.txt',['EVA_TO_CRO'])['EVA_TO_CRO']
 b=table('batch.txt','OPERATORS SUFFIXES GALLOWS BENCH_GALLOWS LIGATURE_SUFFIXES MEDIAL_UNITS GLYPH_VALUES'.split())
 g=sorted(a.items(),key=lambda item:-len(item[0]))
 g2=[*b['BENCH_GALLOWS'].items(),*b['MEDIAL_UNITS'],*b['GALLOWS'].items(),*b['GLYPH_VALUES'].items()]
 @cache
 def cro(w):return greedy(w,g)
 @cache
 def batch(w):
  l=r=''
  for z,f in b['LIGATURE_SUFFIXES']:
   if w.endswith(z):w=w[:-len(z)];r=f;break
  for z,f in b['OPERATORS']:
   if w.startswith(z):w=w[len(z):];l=f;break
  if not r:
   for z,f in b['SUFFIXES']:
    if w.endswith(z):w=w[:-len(z)];r=f;break
  return l+greedy(w,g2)+r
 # Explicit cross-layer disagreement necessary to preserve the distinction.
 for w,u,v in [('daiin','daiin','dain'),('qokeedy','kosteedy','kosteedi'),
               ('cth','ctrr','htr'),('otorchety','otorhety','otrorhetri'),('shol','šol','šol')]:
  assert cro(w)==u and batch(w)==v,(w,cro(w),batch(w))
 return {'recipe_CRO':cro,'batch_ZFD':batch}
def faces(edn,letter=False):
 file,h=edns[edn];raw=file.read_bytes()
 assert sha256(raw).hexdigest()==h
 archive=defaultdict(dict);dropped=[]
 for line in raw.decode("latin1").splitlines():
  m=re.match(r'^<(f\d+[rv]\d*)\.(\d+)([a-z]?),([^;>]+)(?:;(.))?>[ \t]*(.*)$',line)
  if not m:continue
  p,n,extra,typ,who,s=m.groups()
  key=(int(n),extra if letter else '')
  if edn=='LSI':
   if who not in 'HCT':continue
   if key in archive[p] and who!='H':continue
  if key in archive[p]:dropped.append((p,n,archive[p][key][0],who))
  archive[p][key]=(who,s,extra)
 result={}
 counts=Counter()
 for p,d in archive.items():
  a=[]
  for (n,_),(who,t,extra) in sorted(d.items()):
   counts[who or edn]+=1
   t=re.sub(r'<[^>]*>','',t.replace('<->','.'))
   for w in re.split(r'[.,\s|]+',t):
    w=w.replace('!','')
    if not w:continue
    a.append(w if re.fullmatch('[a-z]+',w)else None)
  result[p]=a
 return result,dict(chosen_lines=counts,duplicate_replaced=dropped,total_loci=sum(counts.values()))
def bilingual(a,soft=False,wild=False):
 # A valid ordered pair must have its second start exactly 11 later.
 name1=('cilidonie','cilidoniê')
 name2='rosopastь'
 def first(w):return wild if w is None else near(w,'cilidonie') if soft else w in name1
 def last(w):return wild if w is None else near(w,'rosopast') if soft else w==name2
 return dict(first=sum(map(first,a)),last=sum(map(last,a)),
        paired=[i+1 for i in range(len(a)-11)if first(a[i])and last(a[i+11])])
def bilingual_control():
 text=pdf('study.pdf')[10]
 rows=re.findall(r'cilidoni[êe].{1,125}?rosopastь',text,re.S)
 assert len(rows)==2
 sets=[]
 for r in rows:
  a=words(re.sub('[’()]','',r))
  u=bilingual(a);v=bilingual(list(reversed(a)))
  assert len(a)==12 and u['paired']==[1] and v['paired']==[]
  sets.append((len(a),a[0],a[-1],u['paired']))
 return sets
def evaluate(data,soft,wild):
 dist=Counter();roles=Counter();freq=Counter();names=Counter();qsum=0
 highest=0;witnesses=[];good_names=[];eligible=[]
 for p,ws in data.items():
  e=investigate(ws,soft,wild)
  qsum+=e['unknown']
  for k,v in e['events'].items():freq[k]+=len(v)
  b=bilingual(ws,soft,wild)
  names['first']+=b['first'];names['last']+=b['last'];names['pairs']+=len(b['paired'])
  if b['paired']:good_names.append([p,b['paired'][:3]])
  n=e['score'];dist[n]+=1;roles[e['roles']]+=1
  if n>highest:highest=n;witnesses=[]
  if n==highest and len(witnesses)<2:witnesses.append([p,e['pos']])
  if e['roles']>=5:eligible.append(p)
 return dict(best=highest,score_dist=dict(sorted(dist.items())),best_with_roles=max(roles),slot_events=dict(sorted(freq.items())),unknown=qsum,
             first_best=witnesses,gate_candidates=eligible,bilingual=names,first_pairs=good_names[:3])
def run():
 check();fixture()
 h=gate()
 assert h['one']['pass_gate'] and h['exact']['pass_gate']
 assert json.dumps(h,indent=2,ensure_ascii=False)+'\n'==Path('gate.json').read_text()
 raw=eye.read_bytes()
 assert sha256(raw).hexdigest()=='a04f0ca60f2b9070ea2f3ed6953e90f461d8569c9a8e2cccdc72dba322a73450'
 pages=pdf(eye);other={i:words(pages[i+35])for i in (list(range(1,76))+list(range(77,84))) if i not in (54,78)}
 layers=build()
 out={'known_bilingual':bilingual_control(),'other_genre_same_domain':dict(n=sum(map(len,other.values())),one=evaluate(other,True,False),exact=evaluate(other,False,False))}
 for k in ('LSI','LSI+44a','IT','ZL'):
  orig,src=faces(k[:3],k.endswith('+44a'))
  record=dict(input=src,pages=len(orig),nonempty=sum(bool(a)for a in orig.values()),n=sum(map(len,orig.values())),modes={})
  for mode,f in layers.items():
   dec={p:[f(w) if w is not None else None for w in row]for p,row in orig.items()}
   inv=Counter(w for ws in dec.values()for w in ws if w is not None)
   record['modes'][mode]=dict(alphabet=''.join(sorted(set(''.join(inv)))),
      known_forms=len(inv),exact=evaluate(dec,False,False),one=evaluate(dec,True,False),any_unknown_one=evaluate(dec,True,True))
  out[k]=record
 return out
if __name__=='__main__':
 o=run()
 Path('test.json').write_text(json.dumps(o,ensure_ascii=False,indent=2)+'\n')
 print(o['known_bilingual'])
 print(o['other_genre_same_domain']['one'])
 for ed,l in o.items():
  if 'modes'not in l:continue
  print(ed,l['n'],l['pages'],l['input']['chosen_lines'])
  for k,m in l['modes'].items():
   print(k,m['alphabet'],m['one']['slot_events'],m['one']['score_dist'],m['one']['unknown'],m['one']['bilingual'],'worst-case:',m['any_unknown_one']['score_dist'],len(m['any_unknown_one']['gate_candidates']),m['any_unknown_one']['bilingual'])

