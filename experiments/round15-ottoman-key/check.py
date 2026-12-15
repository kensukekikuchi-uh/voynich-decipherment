"""No imports from the tested repository or execution of its source.
Read sources only as inert data. Summary statistics, row locations and key diagnostic counts."""
from pathlib import Path
import hashlib,os,json,re,sys,zipfile,csv,io,math
from collections import Counter,defaultdict
from urllib.request import urlopen,Request
H=Path(__file__).resolve().parent;D=Path(os.environ.get('VOY_MARG_DATA',H/'inputs'))
D.mkdir(exist_ok=True,parents=True)
P=json.loads((H/'plan.json').read_text())
for lock in ['locked.txt','locked-extra.txt']:
 for line in (H/lock).read_text().splitlines():
  d,p=line.split();assert hashlib.sha256((H/p).read_bytes()).hexdigest()==d
G='Oshiruko3/voynich-decipherment'
archives={'m15sha.zip':(P['commit'],P['sha256']),
 'm15first.zip':('9b52d8918c4d97873e1e18ed4d44b77db2832542','d5ecd46e801a442bd49ee30bc90421d1b1a2774f36381d348138e1bde84b1bcc')}
def open_commit(fn):
 sha,digest=archives[fn]
 f=D/fn
 if not f.exists() and '--fetch'in sys.argv:
  with urlopen(Request('https://codeload.github.com/'+G+'/zip/'+sha,headers={'User-Agent':'VoynichControl/1.0'}),timeout=120)as r:b=r.read(5_000_001)
  assert hashlib.sha256(b).hexdigest()==digest;f.write_bytes(b)
 assert hashlib.sha256(f.read_bytes()).hexdigest()==digest
 with zipfile.ZipFile(f)as Z:
  assert Z.comment.decode()==sha and sum(i.file_size for i in Z.infolist()) < 10_000_000
  return {q.split('/',1)[-1]:Z.read(q) for q in Z.namelist() if not q.endswith('/')}
a,b=map(open_commit,archives)
get=lambda name:a[name].decode('utf8')
s1,s2,s3=[get(next(k for k in a if k.startswith('scripts/0'+i+'_'))) for i in '123']
# Only literal lists of short lowercase strings, never evaluate Python.
def affix(prop):
 txt=re.search('^'+prop+r' = sorted\((\[[a-z\', ]+\]),',s1,re.M)[1]
 assert re.fullmatch(r"\['[a-z]+'(?:, '[a-z]+')*\]",txt)
 return sorted(re.findall("'([a-z]+)'",txt),key=lambda w:-len(w))
pfx=affix('PREFIXES');sfx=affix('SUFFIXES')
def parse(w):
 p=next((p for p in pfx if len(p)<len(w) and w.startswith(p)),'')
 r=w[len(p):]
 s=next((s for s in sfx if len(s)<len(r)and r.endswith(s)),'')
 return p or '[NONE]',r[:len(r)-len(s)],s or '[NONE]'
def tokenize():
 ln='f1r.1';i=0
 for raw in get('data/voynich_raw.txt').splitlines():
  u=raw.strip()
  if not u or u.startswith('#'):continue
  if u.startswith('<') and '>'in u:ln=u[1:u.index('>')]
  body=re.sub(r'<[^>]+>','',u).lower()
  for seg in re.findall(r'[^.,;\s]+',body):
   w=''.join(q for q in seg if q.isalpha())
   if not w:continue
   i+=1;yield [str(i),ln.split('.')[0],ln,w,*parse(w)]
src=list(tokenize());tab=list(csv.reader(io.StringIO(get('results/voynich_full_sequence.csv'))))[1:]
badrows=[i+1 for i,(q,w) in enumerate(zip(src,tab)) if q!=w]
assert len(src)==len(tab) and not badrows
r=json.loads(get('lexicon/voynich_ottoman_lexicon_top500.json'));lex={v['root']:v for v in r}
mat=json.loads(get('lexicon/voynich_grammar_matrix.json'))
nil=lambda w,m:m in (f'specific {w} entity',f'specialized alchemical/botanical term ({w})')
generic={w for w,u in lex.items() if nil(w,u['meaning_core'])}
def short(w):return lex[w]['meaning_core'].split('(')[0].split(',')[0].strip().lower()if w in lex else None
med=Counter(t[3] for t in src);freq=Counter(t[5] for t in src)
def stat(fr):
 n=sum(fr.values());return {'n':n,'types':len(fr),'IC':sum(u*(u-1) for u in fr.values())/n/(n-1),'H':-sum(u/n*math.log2(u/n) for u in fr.values())}
def common(fr,n):return sorted(fr,key=lambda w:(-fr[w],w))[:n]
def roots(fr,w):return sum(fr[v] for v in w)
def profile(names):
 rows=[t for t in src if t[1] in names];c=Counter(t[5] for t in rows)
 return {'loci':len(set((q[1],q[2])for q in rows)),'n':len(rows),'types':len(c),'dict_hit':roots(c,lex),'non_template':roots(c,lex.keys()-generic),'template':roots(c,generic),'no_entry':roots(c,c.keys()-lex.keys())}
def byslots(i,ls):
 return {w:{'rule':w in (pfx if i==4 else sfx),'slots':sum(t[i]==w for t in src),'edges':sum(t[3].startswith(w) if i==4 else t[3].endswith(w)for t in src)}for w in ls}
u=common(freq,500)
run={'initial_sha':archives['m15first.zip'][0],'current_sha':P['commit'],
     'changed':sorted(k for k in a.keys()|b.keys()if a.get(k)!=b.get(k)),
     'hashes':{k:hashlib.sha256(x).hexdigest()for k,x in a.items()},
     'source_header':get('data/voynich_raw.txt').splitlines()[0],
     'parsed_rows':len(src),'nonmatching_csv':len(badrows),
     'words':stat(med),'stems':stat(freq),'lexicon':{'n_entries':len(r),'n_keys':len(lex),'different_counts':sum(v['frequency']!=freq[v['root']] for v in r),'n_absent':sum(w not in freq for w in lex),'n_template':len(generic),'by_template':dict(Counter('specific' if lex[w]['meaning_core'].startswith('specific') else 'specialized' for w in generic)),'n_not_top500':len(lex.keys()-set(u))},
     'cumulative':{k:{'listed_unique':len(set(z['root'] for z in r[:k])),'sum_field':sum(z['frequency'] for z in r[:k]),'frequency_top':roots(freq,common(freq,k)),'listed':roots(freq,set(z['root']for z in r[:k]))} for k in (10,25,50,100,200,500)},
     'all':profile(set(q[1]for q in src)),
     'counts':{'prefix':byslots(4,P['example_prefix']),'suffix':byslots(6,P['example_suffix']+['iin']),'coupled':{'qo_iin':sum((t[4],t[6])==('qo','iin')for t in src),'che_y':sum((t[4],t[6])==('che','y')for t in src)}},
     'prefix_slots_key':'prefix_slots'in mat,'suffix_slots_key':'suffix_slots'in mat,
     'literal_void_uses':{'prefix':sum(t[4]=='[NONE]'for t in src),'suffix':sum(t[6]=='[NONE]'for t in src)},
     'code03':profile(['f103r','f1r','f57r','f57v'])}
names=sum(P['rows'],[]);assert len(set(names))==len(names)
run['sample']={'n_names':len(names),'absent':[f for f in names if not any(t[1]==f for t in src)],
               'by_name':{f:profile([f]) for f in names},'by_row':[profile(fs)for fs in P['rows']],'total':profile(names)}
train=Counter(t[5]for t in src if t[1]not in names);te=freq-train
known=common(train,500)
run['sample']['exclude_all_rows_train']={'train':sum(train.values()),'train_types':len(train),'test':sum(te.values()),'hit':roots(te,known),'overlap_with_pub':len(set(known)&lex.keys()),'never_in_train':roots(te,te.keys()-train.keys())}
newlex=dict(zip(lex,list(lex.values())[1:]+list(lex.values())[:1]))
run['rotated_meanings']={'changed_keys':sum(newlex[w]['meaning_core']!=lex[w]['meaning_core'] for w in lex),'hits':roots(freq,newlex),'token_meanings_changed':sum(freq[w]for w in newlex if newlex[w]['meaning_core']!=lex[w]['meaning_core'])}
def distances(x,y):
 a=list(range(len(x)+1))
 for j,w in enumerate(y,1):
  b=[j]
  for i,v in enumerate(x):b.append(min(a[i+1]+1,b[i]+1,a[i]+(w!=v)))
  a=b
 return a[-1]
lines=defaultdict(list)
for t in src:lines[t[2]].append(t[3])
paper=get(P['paper']).splitlines()
records={};details=[]
for idx,text in enumerate(paper):
 m=re.fullmatch(r'\\textbf\{(f[0-9]+[rv][0-9]*) Line 1\}: \\texttt\{([^{}]+)\}\\\\',text)
 if not m:continue
 fol,w=m.groups();x=w.split()
 g=re.findall(r'\[([^\[\]]+)\]',paper[idx+1].split(r'\texttt{',1)[1])
 assert len(x)==len(g)
 found=[k for k in lines if k.split(',')[0]==fol+'.1'];assert len(found)<=1
 other=[k for k in lines if lines[k]==x]
 y=lines[found[0]]if found else []
 counts=Counter()
 for j,(a1,gloss)in enumerate(zip(x,g),1):
  p,u0,s=parse(a1);v=short(u0);q=gloss.lower().split('+')
  counts['words']+=1;counts['same_position']+=int(j<=len(y)and a1==y[j-1]);counts['entry']+=int(v is not None)
  counts['specific']+=int(v is not None and u0 not in generic)
  counts['gloss_component']+=int(v in q)
  counts['slot_exact']+=int(([p] if p!='[NONE]'else [])+[v]+([s]if s!='[NONE]'else [])==q)
  details.append([fol,idx+1,j,a1,p,u0,s,int(v is not None),int(u0 in generic),int(v in q)])
 records[fol]={'paper_line_no':idx+1,'source_locus':found,'source_words':len(y),'exact':x==y,'word_distance':distances(x,y),'also_at':other,'scoring':dict(counts)}
assert list(records)==P['lines']
run['examples']={'rows':records,'total':dict(sum((Counter(t['scoring'])for t in records.values()),Counter()))}
with (H/'diagnostics.csv').open('w',encoding='utf8',newline='')as f:
 w=csv.writer(f);w.writerow('folio tex_line index word pref stem suff dict template gloss_exact_component'.split());w.writerows(details)
(H/'results.json').write_text(json.dumps(run,indent=1,sort_keys=True,ensure_ascii=False)+'\n')
for name in ['words','stems','lexicon','cumulative','all','counts','code03','rotated_meanings','sample','examples']:
 print(name,{k:v for k,v in run[name].items()if k!='by_name'})
