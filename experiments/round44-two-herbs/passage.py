"""Independent static reconstruction of Ruckman's Phase13._run_full_decode
(default args; not separately saved Phase12 outputs). Never imports archive."""
from candidate import *
def expr(module,name):
 for node in ast.parse(read('src/voynich/modules/'+module+'.py')).body:
  t=node.target if isinstance(node,ast.AnnAssign) else node.targets[0] if isinstance(node,ast.Assign) else None
  if getattr(t,'id','')==name:return node.value
 raise ValueError(name)
def field(module,name):return ast.literal_eval(expr(module,name))
def humoral():
 V=get_json('circa_instans')['LATIN_QUALITY_WORDS']
 tree=expr('phase12/budgeted_csp','HUMORAL_VOCAB')
 out={}
 for key,node in zip(tree.keys,tree.values):
  starts=tuple(c.ifs[0].args[0].value for c in [node.left.left.generators[0],node.left.right.generators[0]])
  out[key.value]={w for w in V if w.startswith(starts)}|set(ast.literal_eval(node.right))
 return out
hum=humoral()
D=static('phase11/csp_decoder')
sigla,ends,fw=map(D.get,['SIGLA_MAP','SUFFIX_MAP','FUNCTION_WORDS'])
assert not set(fw.values())&set(targets.values())
suffixpos=field('phase12/syntactic_scaffolder','SUFFIX_POS_MAP')
posend=field('phase12/ngram_mask_solver','LATIN_POS_ENDINGS')
def matrix(words):
 vocab=dict(Counter(words).most_common(1001));mat=defaultdict(Counter)
 for a,b in zip(words,words[1:]):
  if a in vocab and b in vocab:mat[a][b]+=1
 return {(a,b):n/sum(row.values()) for a,row in mat.items() for b,n in row.items()}
T0=corpus()[0];trans=matrix(T0)
def tr(a,b):return trans.get((a,b),0.)
assert all(len(c)==1 for v in (Vc,Lc,sem) for c in v.values())
@lru_cache(None)
def bestsig(s):
 if s in vocab:return (s,)
 if len(s)<9:return ()
 # A single edit of a hyphen-separated sequence of one-letter classes
 # which yields a valid such sequence can only be a substitution.
 return tuple(sorted(k for k in vocab if len(s)==len(k) and sum(x!=y for x,y in zip(s,k))==1))
def scorekey(pair):return (-pair[0],pair[1])
def phase1(word,pre,suf,panel,used,N,neutral=False,flat=False):
 p,x,s=decompose(word,pre,suf)
 scores=[]
 for sk,wgt in native(x).items():
  group=bestsig(sk)
  if not group or len(vocab[group[0]])>15:continue
  for c in vocab[group[0]]:
   f=freq[c]/len(T0)
   a=bool(p and c.startswith(tuple(sigla.get(p,[] if neutral else ['']))))
   b=bool(s and c.endswith(tuple(ends.get(s,[] if neutral else ['']))))
   score=10*(a+b)+50*(c in panel)+(0 if flat else f)
   score*=wgt*.1**max(0.,used[c]-max(.5,N*f))
   scores.append((score,c))
 scores.sort(key=scorekey)
 win=scores[0][1] if scores and scores[0][0]>=20 else None
 if win:used[win]+=1
 return win,suffixpos.get(s,'UNK'),scores
def context(i,state):
 a=next((j for j in range(i-1,-1,-1) if state[j]),None);b=next((j for j in range(i+1,len(state)) if state[j]),None)
 return a,b,state[a] if a!=None else None,state[b] if b!=None else None
def function(i,token,x,y,state):
 if token not in fw or not(x and y):return
 if sum(1 for v in state[max(0,i-2):i+3] if v)<2:return
 c=fw[token]
 return c if tr(x,c)+tr(c,y)>=.01 else None
def phase2(i,token,tag,near,panel):
 a,b,x,y=near
 cands={w for sk in native(token) for s in bestsig(sk) for w in vocab[s]}
 pos=tuple(posend.get(tag,[]))
 shortlist={w for w in cands if w.endswith(pos)} or cands
 scores=sorted([((tr(x,c)+tr(c,y))*(3 if c in panel else 1),c) for c in shortlist],key=scorekey)
 top=native(token)
 threshold=3.5 if top and len(max(top,key=top.get))>=11 else 5.
 if x and y and i-a<=3 and b-i<=3:threshold*=.6
 accept=bool(scores and scores[0][0] and (len(scores)==1 or not scores[1][0] or scores[0][0]/scores[1][0]>=threshold))
 return scores[0][1] if accept else None,scores,threshold
def decode(f,words,pre,suf,debug=None,nohum=False,neutral=False,flat=False):
 used=Counter();panel=hum.get(meta.get(f,{}).get('humoral'),set()) if not nohum else set()
 initial=[];tags=[]
 for i,t in enumerate(words):
  win,tag,scores=phase1(t,pre,suf,panel,used,len(words),neutral,flat)
  if debug is not None and i in debug:debug[i].update(raw=t,parts=decompose(t,pre,suf),pos=tag,first=scores,first_output=win)
  # The regex allows only uppercase letters and underscores in POS,
  # so a bracket containing the digit in VERB_3P acts as an anchor.
  initial.append(win or ('[verb]' if tag=='VERB_3P' else None));tags.append(tag)
 state=initial.copy()
 for i,t in enumerate(words):
  if state[i]:continue
  near=context(i,initial)
  chosen=function(i,t,*near[2:],state)
  if chosen:state[i]=chosen;continue
  state[i],scores,threshold=phase2(i,t,tags[i],near,panel)
  if debug is not None and i in debug:debug[i].update(left=near[2],right=near[3],left_i=near[0],right_i=near[1],second=scores,threshold=threshold)
 for k in range(3):
  orig=state.copy()
  for i in (range(len(state)) if k==1 else range(len(state)-1,-1,-1)):
   if state[i] or words[i] not in fw:continue
   state[i]=function(i,words[i],*context(i,state)[2:],state)
  if state==orig:break
 final=[w if w!='[verb]' else None for w in state]
 for i in debug or {}:debug[i]['final']=final[i]
 return final,sum(1 for w in initial if not w or w=='[verb]')
def compare(page,reading):
 expected=byname[page];resolved={w for w in reading if w}
 exact=sorted(w for w in expected if w in resolved and ' ' not in w)
 stem={w:sorted(x for x in resolved if x.startswith(w[:max(4,len(w)-3)])) for w in expected if w not in exact and ' ' not in w and len(w)>4}
 return dict(exact=exact,stem={k:v for k,v in stem.items() if v},n=len(reading),resolved=sum(x!=None for x in reading),two=[(i+1,w) for i,w in enumerate(reading) if w in targets.values()])
def run(source='ZL3b-n.txt',**options):
 pages,seq,loc,_=ivtff(source);pre,suf,*_=valid(seq)
 raw=record(source)['result']
 rows={};why={};checks={}
 for page,words in pages.items():
  if not byname.get(page) or len(words)<5:continue
  debug={r['number']-1:{'position':r['position']} for r in raw.get(page,{}).get('targets',[])}
  out,b=decode(page,words,pre,suf,debug,**options)
  rows[page]=compare(page,out)
  if debug:why[page]=list(debug.values())
  if page=='f96v' and source=='ZL3b-n.txt':
   assert words[34]=='choraryctol'
   for opt in ('choraryctol','chorary ctol','chor aryctol','chor ary ctol','chororyctol','chorory ctol','chor oryctol','chor ory ctol'):
    altered=words[:34]+opt.split()+words[35:]
    r,b=decode(page,altered,pre,suf,**options)
    checks[opt]=dict(output=r[34:34+len(opt.split())],ruta=r.count('ruta'))
 return dict(pages=len(rows),exact={k:v['exact']for k,v in rows.items() if v['exact']},two={k:v['two'] for k,v in rows.items() if v['two']},details=why,all=rows,segmentation=checks)
if __name__=='__main__':
 variants={'main':{},'nohum':dict(nohum=True),'strict_affix':dict(neutral=True),'flat_freq':dict(flat=True),'IT':dict(source='IT2a-n.txt'),'RF':dict(source='RF1b-e.txt')}
 out={k:run(**v) for k,v in variants.items()}
 print(json.dumps(out,indent=2,sort_keys=True))
