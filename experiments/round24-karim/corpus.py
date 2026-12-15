"""Recover the authors' exact advertised strings; do not execute downloaded code.
Python 3.10+, standard library; direct XML read as primary-source lexical data.
"""
from pathlib import Path
import sys,os,re,collections,hashlib,json,zipfile,itertools
from urllib.request import urlopen,Request
from xml.etree import ElementTree as ET
from collections import Counter
H=Path(__file__).resolve().parent;D=Path(os.getenv('VOY_MARG_DATA',H/'inputs'))
def read(k):return json.loads((H/k).read_text())
def sha(b):return hashlib.sha256(b).hexdigest()
def save(k,x):
 s=json.dumps(x,ensure_ascii=False,indent=1)+'\n'
 if '--save' in sys.argv:(H/k).write_text(s)
 else:assert (H/k).read_text()==s,k
def lock():
 for l in (H/'LOCK').read_text().splitlines():
  h,n=l.split();assert sha((H/n).read_bytes())==h,n
def src(k):
 m=read('sources.json')[k]
 p=next((d/k for d in (D,H.parent,H.parent/'structure') if (d/k).exists()),D/k)
 if not p.exists()and '--fetch'in sys.argv:
  D.mkdir(exist_ok=True,parents=True)
  b=urlopen(Request(m['url'],headers={'User-Agent':'Manuscript evidence audit/1.0'}),timeout=200).read()
  assert sha(b)==m['sha256'],k
  p.write_bytes(b)
 assert sha(p.read_bytes())==m['sha256'],k
 return p
def originals():
 with zipfile.ZipFile(src('m24karim.xlsx'))as f:
  xml=lambda k:ET.fromstring(f.read(k))
  ss=[''.join(k.itertext())for k in xml('xl/sharedStrings.xml')]
  def rows(i):
   data=xml(f'xl/worksheets/sheet{i}.xml')
   assert not data.findall('.//{*}f')
   return [[ss[int(v.text)]if c.get('t')=='s'else v.text for c in r.findall('{*}c')if(v:=c.find('{*}v'))is not None]for r in data.findall('.//{*}row')]
  d,c=rows(1),rows(2)
  assert c[0][2]=='النص الأصلي'and d[0][0]=='الكلمة' and d[0][3]=='التكرار' and d[0][5]=='الصفحة'
  assert {r[2].split(' - ')[1]for r in c[1:]}=={'النص الكامل في المصدر'}
  plans={r[0]:r[2].split(' - ')[0].split()for r in c[1:]}
  lex={r[0]:(r[5],int(r[3]))for r in d[1:]}
  assert len(lex)==43 and len(plans)==13 and all(w in lex for q in plans.values()for w in q)
  assert plans['f99r']==['qot','dar','qokedy','ykedy']and plans['f102r']==['qot','dar','qokedy','okedy']
  assert plans['f68r']==plans['f70v'][:3] and len(plans['f70v'])==4
  return lex,plans
def load(k,comma):
 rows=[]
 for l in src(k).read_text().splitlines():
  r=re.match(r'^<(f\w+)\.([0-9]+),([^>]+)>\s*(.*)',l)
  if not r:continue
  panel,line,typ,z=r.groups();n=panel+'.'+line
  if n=='f89v2.26':continue
  z=z.replace('<->','.').replace('<~>','.')
  z=re.sub(r'<[^>]*>','',z)
  z=re.sub(r'\[[^\]]*\]|@\d+;','?',z).replace('{','').replace('}','')
  z=z.replace(',','.' if comma else '')
  ws=[w for w in z.split('.') if w]
  if not ws:continue
  base=re.match(r'(f\d+[rv]|fRos)(\d*)$',panel)
  assert base,panel
  rows.append((base[1],int(base[2]or 0),int(line),n,typ,ws))
 assert len(set(i[3]for i in rows))==len(rows)
 return rows
def on(rows,side):return sorted([r for r in rows if r[0]==side],key=lambda r:(r[1],r[2]))
def flatten(rows):return [w for x in rows for w in x[-1]]
def hits(x,q):
 n=len(q)
 return [i+1 for i,v in enumerate(x)if v==q[0]and x[i:i+n]==q]
def subseq(x,q):
 i=iter(x)
 return all(w in i for w in q)
def same_line(data,q):
 return [(n,i)for s,j,l,n,t,x in data for i in hits(x,q)]
def score(rows,side,q,whole,joined):
 a=on(rows,side);x=flatten(a);s=''.join(x);g=''.join(q)
 assert x,side
 return {'panel_ids':sorted({r[3].split('.')[0]for r in a}),'surface_tokens':len(x),
  'specified_row_loci':same_line(a,q),'all_row_loci':same_line(rows,q),
  'face_any_line_contig':len(hits(x,q)),'face_subsequence':subseq(x,q),
  'face_bag':not(Counter(q)-Counter(x)), 'face_joined_string':g in s,
  'face_every_part_substring':all(w in s for w in q),'face_atom_counts':[x.count(w)for w in q],
  'face_atom_substrings':[s.count(w)for w in q],
  'anywhere_contig_token':len(hits(whole,q)),'anywhere_joined_string':joined.count(g),
  'anywhere_atom_counts':[whole.count(w)for w in q]}
def maxcover(word,lex):
 # best nonoverlapping total number of characters; zero credit for skipped positions
 z=[0]
 for j in range(1,len(word)+1):
  z.append(max([z[-1]]+[z[j-len(w)]+len(w)for w in lex if j>=len(w)and word.startswith(w,j-len(w))]))
 return z[-1]
def explain(whole,lex):
 freq=Counter(w for w in whole if re.fullmatch('[a-z]+',w))
 den=sum(freq.values());ch=sum(len(w)*v for w,v in freq.items())
 def curve(keys):
  return {'types':sum(w in keys for w in freq),'tokens':sum(v for w,v in freq.items()if w in keys),
    'token_characters':sum(len(w)*v for w,v in freq.items()if w in keys),
    'max_substring_characters':sum(maxcover(w,keys)*v for w,v in freq.items()),
    'whole_tokens_via_substrings':sum(v for w,v in freq.items()if maxcover(w,keys)==len(w))}
 return {'denom':{'types':len(freq),'tokens':den,'characters':ch},
         'proposed':curve(list(lex)),'frequent43':curve([w for w,v in sorted(freq.items(),key=lambda kv:(-kv[1],kv[0]))[:43]])}
def run():
 lock()
 for k in read('sources.json'):src(k)
 lex,plans=originals()
 out={'rows':{side:{'xlsx_row':i+2,'words':len(q),'sha256_space_ascii':sha(' '.join(q).encode())}for i,(side,q)in enumerate(plans.items())},
    'dictionary_sum_frequency':sum(v for f,v in lex.values()),'sets':{}}
 for f in read('sources.json'):
  if not f.endswith('.txt'):continue
  for sep in [True,False]:
   tag=f.split('.')[0]+('/split' if sep else '/join')
   data=load(f,sep);whole=flatten(data);joined=''.join(whole)
   by={side:score(data,side,q,whole,joined)for side,q in plans.items()}
   control=score(data,'f102r','polaiin shocthy qoteol loiiin'.split(),whole,joined)
   if tag=='ZL3b-n/split':assert control['specified_row_loci']==[('f102r1.3',1)]
   vocab=[]
   for i,(w,(side,nref))in enumerate(lex.items(),2):
    x=flatten(on(data,side))
    vocab.append({'xlsx_row':i,'w':w,'side':side,'side_n':x.count(w),'side_substrings':''.join(x).count(w),'all_n':whole.count(w),'listed_n':nref})
   sums={'on_stated_line':sum(bool(v['specified_row_loci'])for v in by.values()),'any_row':sum(bool(v['all_row_loci'])for v in by.values())}
   for test in ['face_any_line_contig','face_subsequence','face_bag','face_joined_string','face_every_part_substring','anywhere_contig_token','anywhere_joined_string']:
    sums[test]=sum(bool(v[test])for v in by.values())
   sums.update({k:sum(bool(v[k])for v in vocab)for k in ('side_n','side_substrings','all_n')})
   sums['identical_counts']=sum(v['listed_n']==v['all_n']for v in vocab)
   a=out['sets'][tag]={'records':len(data),'tokens_any':len(whole),'claims':by,'vocab':vocab,'control':control,'counts':sums}
   if tag=='ZL3b-n/split':a['coverage']=explain(whole,lex)
   print(tag,sums)
 save('results.json',out)
if __name__=='__main__':run()

