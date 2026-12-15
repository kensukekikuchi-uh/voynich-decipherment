"""Check v3. No code from remote sources is executed. See README.md."""
from pathlib import Path
from collections import Counter,defaultdict
import os,sys,hashlib,json,re,itertools,unicodedata
from urllib.request import Request,urlopen
import fitz
H=Path.cwd();D=Path(os.getenv('VOY_MARG_DATA',H/'inputs'))
def sha(b):return hashlib.sha256(b).hexdigest()
def read(k):return json.loads((H/k).read_text())
meta=read('sources.json')|read('supplement.json')
def lock():
 for name in ('LOCK','LOCK2'):
  for line in (H/name).read_text().splitlines():
   h,n=line.split();assert h==sha((H/n).read_bytes()),n
def src(k):
 m=meta[k]
 fn=next((d/k for d in [D,H.parent,H.parent/'structure']if (d/k).exists()),D/k)
 if not fn.exists() and '--fetch'in sys.argv:
  D.mkdir(exist_ok=True,parents=True)
  b=urlopen(Request(m['url'],headers={'User-Agent':'Manuscript evidence audit/1.0'}),timeout=225).read()
  assert sha(b)==m['sha256'],k
  fn.write_bytes(b)
 b=fn.read_bytes();assert sha(b)==m['sha256'],k
 if 'archive_md5'in m:assert 'md5:'+hashlib.md5(b).hexdigest()==m['archive_md5']
 return fn
def latin(x):return re.sub('[^a-z]','',x.lower())
def arab(x):
 return ''.join(ch for ch in x if 0x600<=ord(ch)<0x700 and ch!='ـ' and unicodedata.category(ch)[0]=='L')
def debrace(x):return x.replace('{','').replace('}','')
def spelling(s):
 return debrace(re.sub(r'\[plant stem break\]|\(\+.*$','',s)).replace(',','').split()
def published():
 f=fitz.open(src('m25ck-v3.pdf'));assert len(f)==15
 spans={p:[(round(s['origin'][0]),round(s['origin'][1]),s['text'].strip())for b in f[p-1].get_text('dict')['blocks']for r in b.get('lines',[])for s in r['spans']if s['text'].strip()]for p in range(6,14)}
 def get(p,a,b,c=0,d=600):
  return ' '.join(t for x,y,t in spans[p]if a<=y<b and c<=x<d)
 heads=dict(zip('ABCDEFG',[101,137,173,209,258,294,330]))
 matrix={s:spelling(get(6,y,y+30,329))for s,y in heads.items()}
 windows={'A':(6,410,498),'B':(8,440,490),'C':(9,490,534),'D':(10,295,332),'E':(11,425,461),'G':(13,96,124)}
 lines={}
 for s,(p,a,b) in windows.items():
  t0=get(p,a,b);assert t0.startswith('Verbatim EVA'), (p,t0)
  t=t0.split('): ',1)[1]
  if t.startswith('Line 1:'):t=t[8:]
  lines[s]=[spelling(q)for q in re.split(' Line [2345]: ',t)]
 names={'A':'f1r','B':'f1v','C':'f88r','D':'f75v','E':'f103r','G':'f41r'}
 ranges=[('A',6,568,789),('A',7,108,795),('A',8,108,176),('B',8,559,775),('B',9,108,290),('C',9,590,790),('C',10,108,124),('D',10,420,795),('D',11,105,213),('E',11,530,790),('E',12,108,122),('F',12,449,709),('G',13,220,453)]
 rows=defaultdict(list)
 for s,p,a,b in ranges:
  ys=[y for x,y,t in spans[p]if x==57 and a<=y<=b and (s!='F'or t.startswith('f'))]
  for y,z in zip(ys,ys[1:]+[min(b+24,799)]):
   if s=='F':
    labels=re.findall(r'f\d+[rv]\d?',get(p,y-3,z-3,54,140));w=get(p,y-3,z-3,140,220);cut=(220,330);assert labels
   else:
    labels=[names[s]];w=get(p,y-3,z-3,54,129);cut=(129,252)
   l=latin(get(p,y-3,z-3,*cut));a1=arab(get(p,y-3,z-3))
   rows[s].append(dict(sample=s,name=f'{p}:{y}',w=debrace(w),faces=labels,lat=l,ar=a1))
 assert [len(rows[s])for s in 'ABCDEFG']==[44,17,8,19,11,8,8],{s:len(v)for s,v in rows.items()}
 for s,rr in rows.items():
  flat=' '.join(r['w']for r in rr).split()
  assert all(r['lat']and r['ar']for r in rr),[r['name']for r in rr if not r['lat'] or not r['ar']]
  assert matrix[s]==(flat if s=='F'else lines[s][0]), (s,matrix[s],flat,lines.get(s))
  if s!='F':assert flat==sum(lines[s],[]),(s,flat,lines[s])
 return names,lines,rows

def transfer(rows):
 aa=defaultdict(list);ab=[]
 all1=defaultdict(list)
 multiple=[]
 for s,rr in rows.items():
  for r in rr:
   if ' 'in r['w']:multiple.append(r['name']);continue
   all1[r['w']].append(r)
   if s=='A':aa[r['w']].append(r)
   elif r['w'] in aa:ab.append(r)
 td={}
 for k,d in [('lat','Latin'),('ar','Arabic')]:
  e=[w for w,a in aa.items()if len(set(r[k]for r in a))>1]
  hit=[{'w':r['w'],'source':aa[r['w']][0]['name'],'test':r['name'],'test_sample':r['sample'],'same_hand':r['sample']in 'BC','ok':r[k]==aa[r['w']][0][k]}for r in ab if r['w']not in e]
  td[d]={'ambiguous_in_A':e,'comparison':hit,'exact':sum(r['ok']for r in hit),'tests':len(hit),
    'types_exact_all_test_rows':{w:all(r['ok']for r in hit if r['w']==w)for w in sorted({r['w']for r in hit})},
    'global_multireading_by_row':{w:[r['name']for r in a]for w,a in all1.items()if len(set(r[k]for r in a))>1}}
 macros={'pchedar':'Posuit contere [in] darium','qokedy':'Quantum coquetur','shedy':'Succus sedetur'}
 m={w:[[r['name'],r['lat']==latin(pred)]for r in all1[w]if r['sample']!='A']for w,pred in macros.items()}
 ped={'cth':'conterere','ckh':'concoquere','cph':'conponere','cfh':'confiltrare'}
 p={g:[[r['name'],r['lat'].startswith(pred)]for w,a in all1.items()if w.startswith(g)for r in a]for g,pred in ped.items()}
 return {'assigned_counts':{s:len(rr)for s,rr in rows.items()},'multiword_not_used':multiple,'A_distinct_singletons':len(aa),'p5_macros':m,'verbatim_pedestal_prefixes_not_inflection':p,**td}
def split(s,comma='.'):
 s=re.sub(r'<![^>]*>|<[%$]>','',s).replace('<->','.')
 s=re.sub(r'<[^>]*>|\[[^\]]*\]|@\d+;|%+','?',s)
 s=debrace(s).replace('!','').replace(',',comma).strip('.')
 return [w for w in re.split(r'\.+',s) if w]
def records(k):
 d=src(k).read_text('latin1')
 rr=defaultdict(list)
 for line in d.splitlines():
  m=re.match(r'^<([\w]+)\.(\d+[a-z]?),.(..)(?:;(.))?>\s*(.*)',line)
  if not m:continue
  face,n,typ,h,s=m.groups()
  rr[h or '-'].append((face,n,typ,s.strip()))
 assert sum(len(x)for x in rr.values())==sum(l.startswith('<')and ','in l.split('>',1)[0]for l in d.splitlines())
 return rr
def comparable(rr,faces,lines,comma='.'):
 bundle=defaultdict(list); allrec=defaultdict(list)
 for face,n,typ,s in rr:
  w=split(s,comma);allrec[face].append((n,typ,w))
  if typ=='P0':bundle[face].append((n,typ,w))
 stripped={face:''.join(''.join(w)for n,typ,w in rr0)for face,rr0 in allrec.items()}
 allw={face:' '+' '.join(w for n,typ,x in rr0 for w in x)+' 'for face,rr0 in allrec.items()}
 loc={}
 for s,face in faces.items():
  total=sum(lines[s],[]);comp=[]
  for i,w in enumerate(lines[s]):
   if i>=len(bundle[face]):comp.append({'locus':None,'full':False});continue
   p=next((u for u in bundle[face]if u[0]==str([1,3][i]if s=='D'else 7 if s=='C'else i+1)),None)
   if not p:comp.append({'locus':None,'full':False});continue
   n,typ,v=p
   same=[j+1 for j,(a,b)in enumerate(zip(w,v))if a==b]
   comp.append({'locus':face+'.'+n,'exact':len(same),'paper':len(w),'witness':len(v),'full':w==v,'prefix':v[:len(w)]==w,'mismatch_positions':[j+1 for j,(a,b)in enumerate(itertools.zip_longest(w,v))if a!=b], 'line_alone_all_faces':[f for f,x in allw.items()if ' '+' '.join(w)+' 'in x]})
  pfx=bundle[face]
  loc[s]={'lines':comp,'source_starts_at_first_P0':bool(pfx)and sum((w for _,_,w in pfx),[])[:len(total)]==total,
    'single_face_any_locus':[f for f,x in allw.items()if ' '+' '.join(total)+' 'in x],
    'single_face_spaces_removed':[f for f,x in stripped.items()if ''.join(total)in x]}
 return loc
ZPAN='f70v2 f70v1 f71r f71v f72r1 f72r2 f72r3 f72v3 f72v2 f72v1 f73r'.split()
def zodiac(rr,rows,comma='.'):
 labs=defaultdict(list);rings=defaultdict(list)
 for face,n,typ,s in rr:
  if face not in ZPAN or typ not in('Lz','Cc'):continue
  (labs if typ=='Lz'else rings)[face].append((n,split(s,comma)))
 total=[w for a in labs.values()for n,w in a]
 one=[w[0]for w in total if len(w)==1]
 known=[w for w in one if re.fullmatch('[a-z]+',w)]
 def pref(ws):
  return {'n':len(ws),'o':sum(w.startswith('o')for w in ws),'other_o':sum(w.startswith('o')and not w.startswith(('ot','ok','ol','or','od'))for w in ws)}
 out={}
 for r in rows['F']:
  w=r['w'];d=out[w]={}
  for f in r['faces']:
   d[f]={'Lz_single':[n for n,x in labs[f]if x==[w]],'Lz_multi':[n for n,x in labs[f]if w in x and len(x)!=1],'Cc':[n for n,x in rings[f]if w in x]}
 singles={r['w']:[f+'.'+n for f,lst in labs.items()for n,x in lst if x==[r['w']]]for r in rows['F']}
 seq=[r['w']for r in rows['F']if 'f70v2'in r['faces']]
 cycles=[]
 for f,lst in labs.items():
  a=[v[0] if len(v)==1 else '#'for _,v in lst]
  if any((a+a)[i:i+len(seq)]==seq for i in range(len(a))):cycles.append(f)
 return {'Lz':len(total),'all_single':pref(one),'unambiguous_single':pref(known),'panel_matches':out,'exact_single_pairs':sum(bool(v['Lz_single'])for d in out.values()for v in d.values()),'possible_on_any_panel':singles,'sequence_ZL_order_cyclic':cycles}

def summary():
 lock()
 faces,lines,rows=published()
 zlab='ZL_ivtff_2b.txt'
 trans={}
 for k in meta:
  if k.endswith('.txt'):
   for h,rr in records(k).items():
    name=k.split('.')[0]+(':'+h if h!='-'else '')
    z=zodiac(rr,rows);a=comparable(rr,faces,lines)
    if h=='-':
     trans[name]={'rows':len(rr),'texts':a,'zodiac':z,'comma_joined':{'exact_physical_lines':[s+str(i+1)for s,b in comparable(rr,faces,lines,'').items()for i,v in enumerate(b['lines'])if v['full']], 'zodiac_n':zodiac(rr,rows,'')['all_single'],'zodiac_exact':zodiac(rr,rows,'')['exact_single_pairs']}}
    else:
     trans[name]={'rows':len(rr),'exact_physical_lines':[s+str(i+1)for s,b in a.items()for i,v in enumerate(b['lines'])if v['full']], 'any_full_sample':{s:v['single_face_any_locus'] for s,v in a.items()if v['single_face_any_locus']},'flat_full_sample':{s:v['single_face_spaces_removed']for s,v in a.items()if v['single_face_spaces_removed']},'zodiac_pairs':[[w,f]for w,fields in z['panel_matches'].items()for f,d in fields.items()if d['Lz_single']]}
 rr=records(zlab)['-'];ar={(f,n):split(s)for f,n,t,s in rr}
 assert ar['f2v','1']==lines['B'][0] and ar['f2v','2']==lines['B'][1]
 assert ar['f75v','1']+ar['f75v','2']==lines['D'][0]and ar['f75v','3'][:9]==lines['D'][1]
 assert ar['f88r','7']==lines['C'][0]
 # Physical reality of shared spellings other than the uncertain word; B inspected as a documented location correction, not an exact f1v success.
 pairs=[('shol',[('f1r',1,5),('f2v',2,4)]),('sheky',[('f1r',3,2),('f75v',3,2)]),('daiin',[('f1r',4,6),('f2v',2,9),('f75v',3,7)]),('pchedar',[('f75v',1,1)]),('qokedy',[('f75v',1,3)]),('shedy',[('f103r',1,8)])]
 assert all(ar[f,str(n)][i-1]==w for w,refs in pairs for f,n,i in refs)
 loc=read('cells.json');data=read('calls.json')
 margins={}
 for r,v in data.items():
  if not isinstance(v,dict):continue
  calls=v['sequence'];assert len(calls)==12
  tr=[(i+1,c,t)for i,(c,(_,_,_,_,t))in enumerate(zip(calls,loc['order']))if t in ('k','t')]
  margins[r]={'targets_f2v_f1r':calls[0]+calls[7],'controls_n':len(tr),'correct':sum(c==t for _,c,t in tr),'uncertain':[i for i,c,t in tr if c=='?'],'opposite':[i for i,c,t in tr if c!='?'and c!=t]}
 digests={s:[sha(' '.join(lst).encode())for lst in ln]for s,ln in lines.items()}
 return {'pdf_matrix_sections_and_rows_consistent_after_formatting':True,'published_prose_sha256_one_blank_no_braces':digests,'transfer':transfer(rows),'ZL_attested_word_sites_after_correcting_B':pairs,'anonymous_readings':margins,'transcriptions':trans}
if __name__=='__main__':
 if '--sources'in sys.argv:
  for k in meta:src(k)
 res=summary()
 data=json.dumps(res,ensure_ascii=False,indent=1)+'\n'
 if '--save'in sys.argv:(H/'results.json').write_text(data)
 else:assert data==(H/'results.json').read_text()
 print('Latin/Arabic',res['transfer']['Latin']['exact'],res['transfer']['Arabic']['exact'])
 for k,d in res['transcriptions'].items():
  if 'texts'in d:
   print(k,'exact named prose lines',sum(x['full']for p in d['texts'].values()for x in p['lines']),'exact panel pairs',d['zodiac']['exact_single_pairs'],'all Lz singles',d['zodiac']['all_single'],'joined commas',d['comma_joined'])

