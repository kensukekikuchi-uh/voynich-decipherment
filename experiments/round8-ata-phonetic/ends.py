"""Pre-declared glyph-height and endpoint contrast. Counts are not sound values."""
from common import *
def inventory(src):
 exact=collections.Counter();partial=collections.Counter();f78v=[];idset=set()
 for l,ws in src.items():
  for j,w in enumerate(ws,1):
   frame=re.fullmatch('[a-z]chedy',w)
   if frame:
    exact[w[0]]+=1
    if w[0] in 'lx':
     idset.add((l,w))
     if l.startswith('f78v.'):f78v.append([l,j,w])
   elif re.search(r'(^|,)[lx]chedy($|,)',w):partial['at_comma']+=1
   elif w.endswith(('lchedy','xchedy'))and w.isalpha():partial['longer_suffix']+=1
   elif 'chedy'in w and not w.isalpha():partial['other_nonplain_any_chedy']+=1
 return dict(exact_by_initial=exact,not_exact=partial,exact_l_or_x_at_f78v=f78v),idset
def rating(x):
 return 'similar' if x<=.35 else 'extended' if x>=.70 else '?'
def run():
 s=json.loads(Path('packet.json').read_text())['order']
 positions={v['id']:{} for v in s}
 for r in table('letters'):
  if r['word_id'] not in positions or r['letter'] not in ('2','4'):continue
  assert r['eva']=={'2':'c','4':'e'}[r['letter']]
  positions[r['word_id']][r['letter']]=[(int(r['x0'])+int(r['x1']))/2,int(r['y1'])]
 # The missing line's reference used ordinary c/e body bottoms.
 assert not positions['f78v.19.w1']
 positions['f78v.19.w1']={'2':[1091,1460],'4':[1147,1462]}
 blind={}
 for row in Path('READER.md').read_text().splitlines():
  if row.startswith('    '):
   id,l,r=row.split()
   parsexy=lambda p:[tuple(map(int,k.split(','))) for k in p.split(';')]
   blind[id]=(parsexy(l),parsexy(r))
 out={};z,X=inventory(zl);i,Y=inventory(it)
 for v in s:
  a=v['panel'];h=v['h'];x=positions[v['id']];(p,u),(q,w)=x['2'],x['4']
  m=max(-.12,min((w-u)/(q-p),.12))
  line=v['id'].rsplit('.',1)[0]
  assert (line,'lchedy') in X&Y
  choices=[]
  for (xl,yl),(xr,yr) in itertools.product(*blind[a]):
   raw=abs(yl-yr);corr=abs(yl-yr-m*(xl-xr))
   choices.append((raw,corr))
  raw,corr=choices[0]
  mn=max(0,min(map(min,choices))-2)/h;mx=(max(map(max,choices))+2)/h
  out[a]=dict(id=v['id'],claim={'C':'similar','D':'extended','E':'similar'}.get(a),raw_gap=raw,h=h,raw=round(raw/h,4),corr=round(corr/h,4),
    nominal=rating(raw/h),corrected=rating(corr/h),all_range=[round(mn,4),round(mx,4)],numerically_stable=rating(mn) if rating(mn)==rating(mx) else '?',c_e=x)
  print(a,round(raw/h,2),round(corr/h,2),out[a]['all_range'],out[a]['numerically_stable'])
 print(z,i,len(X&Y));writeobj('endpoints.json',{'ZL':z,'IT':i,'common_distinct_line_frame_pairs':len(X&Y),'panel':out})
if __name__=='__main__':run()
