"""Compute how many attested spellings at least tie the proposal, without printing private or whole reference texts."""
from transfer import *
import html,unicodedata
from urllib.request import urlopen,Request
for line in (H/'locked-lexical.txt').read_text().splitlines():
 d,p=line.split();assert hashlib.sha256((H/p).read_bytes()).hexdigest()==d
D.mkdir(parents=True,exist_ok=True)
counters={};surface=Counter();v={}
for fn,(url,dig)in J(H/'lexical-sources.json').items():
 f=D/fn
 if not f.exists() and '--fetch' in sys.argv:
  with urlopen(Request(url,headers={'User-Agent':'VoynichControl/1.0'}),timeout=100)as r:b=r.read()
  assert hashlib.sha256(b).hexdigest()==dig;f.write_bytes(b)
 assert hashlib.sha256(f.read_bytes()).hexdigest()==dig
 terms=re.findall('<a id=miphts16 [^>]*>(.*?)</a>',f.read_text('utf8'),re.I|re.S)
 tok=[]
 for term in terms:
  x=unicodedata.normalize('NFC',html.unescape(term))
  if not re.fullmatch(r'[a-zāčēīōšūžəγϑǰṯŠ\\\-]+',x):continue
  x=x.lower().replace('\\','').replace('-','')
  if x:tok.append(x)
 surface.update(tok)
 a=Counter(norm(s,'vFull') for s in tok)
 counters[fn]=dict(links=len(terms),tokens=len(tok),distinct=len(a),proposed_counts=[a[norm(t,'vFull')]for t in P],
                   den_long=tok.count('dēn'),den_normalized=a['den'])
s=Counter()
for t,n in surface.items():s[norm(t,'vFull')]+=n
def compare(m):
 y=[norm(w,m)for w in s];yp=[norm(w,m)for w in P]
 out=[]
 for i,q in enumerate(V):
  r={w:dist(q,w,m) for w in set(y)}
  target=dist(q,P[i],m)
  tied=[w for w,k in r.items() if k==target]
  entries=[r[w]for w in y]
  out.append(dict(index=i+1,desired_distance=target,surface_observed=s[norm(P[i],'vFull')],surface_precise=surface[P[i]],
                 surface_beaten_by=sum(k<target for k in entries),surface_tie=entries.count(target),surface_at_zero=entries.count(0),
                 skeleton_observed=y.count(yp[i]),skeleton_beaten_by=sum(k<target for k in r.values()),skeleton_tie=len(tied),
                 minimum=min(entries),surface_at_min=entries.count(min(entries))))
 return dict(remaining_distinct=len(set(y)),ranks=out)
c=J(A/'transcriptions.json')['ZL'];f=next(x/c['source'] for x in [D,H.parent,A/'inputs']if (x/c['source']).is_file())
assert hashlib.sha256(f.read_bytes()).hexdigest()==c['sha256']
for line in f.read_text('latin1').splitlines():
 a=re.match(r'^<(f(?:7[5-9]|8[0-4])[rv])\.[^,>]+,.P0>\s*(.+)$',line)
 if not a:continue
 leaf,z=a.groups()
 z=re.sub('<[^>]*>','',z.replace('<->','.')).replace('{','').replace('}','')
 words=z.split('.')
 yes=[x for x in words if re.fullmatch('[a-z]+',x)]
 rr=v.setdefault(leaf,dict(shedy=0,strict_tokens=0,strictly_framed=0,total_tokens=0))
 rr['shedy']+=yes.count('shedy')
 rr['strict_tokens']+=len(yes)
 rr['strictly_framed']+=sum(z=='shedy'for z in words)
 rr['total_tokens']+=len([u for u in words if u])
out={'by_title':counters,'tokens':sum(s.values()),'types':len(s),'proposals':[s[norm(t,'vFull')]for t in P],
     'full':compare('vFull'),'bare':compare('vBare'),'local':v,'ex_f77v':dict(sum((Counter(q)for l,q in v.items()if l!='f77v'),Counter()))}
(H/'lexical-result.json').write_text(json.dumps(out,indent=1,ensure_ascii=False)+'\n')
print(counters);print('all',sum(s.values()),'types',len(s),'observed',out['proposals'])
for mode in ['full','bare']:
 print(mode,'unique readings',out[mode]['remaining_distinct'])
 for r in out[mode]['ranks']:print(list(r.values()))
print('held',out['ex_f77v'],'f77v',v['f77v'],len(v))

