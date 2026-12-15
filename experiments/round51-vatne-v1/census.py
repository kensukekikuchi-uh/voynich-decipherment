from core import *
from collections import Counter, defaultdict
@lru_cache(None)
def graph():
 out={}
 for ed,p in edits.items():
  f,g=body(p);out[ed]=(f,g)
 out['RF']=(out['RF'][0],out['ZL'][1])
 return out
@lru_cache(None)
def stream(ed,face,par,ln,start,end):
 f,g=graph()[ed]
 no=g.get(face,{}).get((par,ln))
 raw=f.get(face,{}).get(no)
 if not raw:return None,(),()
 whole=tuple(sorted({''.join(w[start-1:end]) for w in pathwords(raw)if 0<start<=end<=len(w)}))
 line=tuple(sorted({''.join(a for a in form(raw).split(',')).replace('.','')}))
 return no,whole,line
@lru_cache(None)
def facewords(ed,face):
 return tuple(form(x).replace(',','').replace('.','') for x in graph()[ed][0].get(face,{}).values())
def accept(source):
 x=source; flags=[]
 f=re.sub(' ','',x['folio']).removeprefix('f')
 if not re.fullmatch('[0-9]+[vr][0-9]*',f):flags.append('face')
 m=re.fullmatch(r'p(\d+)\s*l(\d+)\s*w\s*(\d+)(?:\s*[-–]\s*(\d+))?',x['pos'],re.I)
 if not m:flags.append('coordinate')
 if x['font']!='Voynich-EVAHandA' or not re.fullmatch(r'[a-zA-Z ]+',x['cipher']):flags.append('source')
 if not re.fullmatch(r'[A-Za-zéÉ ()\-]+',x['tr']) or not clean(x['tr']):flags.append('roman')
 if any(x[k]==None for k in ['py','ay','by']) or max(abs(x['ay']-x[k])for k in ['by','py'])>8:flags.append('alignment')
 co=None
 if m:
  par,ln,st=map(int,m.groups()[:3]);co=(par,ln,st,int(m.group(4)or st))
 return f,co,flags
def key_pass(s,t):
 a=greedy(s)
 return dict(greedy=a is not None,p23exact=out(a)==clean(t),p23flex=fits(s,t),p23case=fits(s,t,'fold'),LL=fits(s,t,'ll'),LLij=fits(s,t,'ij'),LLsk=fits(s,t,'sk'),Place=diagnostics(s)==[])
def score(source):
 f,co,bad=accept(source);s=code(source['cipher']);t=clean(source['tr'])
 ans={'face':f,'loc':co,'flag':bad,'signature':digest(source['cipher']+'\t'+source['tr']),'baselines':[source[k]for k in ['py','ay','by']]}
 if bad:return ans
 ans['key']=key_pass(s,t);ans['versions']={}
 for ed in edits:
  no,whole,line=stream(ed,f,*co)
  cands=[w for w in whole if plain(w)]
  ans['versions'][ed]=dict(id=no,rangeValid=bool(whole),clean=bool(cands),exact=s in cands,substring=any(s in w for w in cands),line=any(s in w for w in line),face=any(s in w for w in facewords(ed,f)),fullLatin=any(fits(w,t) for w in cands),fullLatinFold=any(fits(w,t,'fold')for w in cands),fullEnd=s in cands and ans['key']['p23flex'],fullFold=s in cands and ans['key']['p23case'],partEnd=any(s in w for w in cands) and ans['key']['p23flex'],partFold=any(s in w for w in cands) and ans['key']['p23case'])
 return ans
def group_metrics(rows):
 r=[q for q in rows if not q['flag']]; ret={'eligible':len(r),'n':len(rows),'flag':dict(Counter(k for v in rows for k in v['flag']))}
 if not r:return ret
 ret.update({'key':{k:sum(v['key'][k]for v in r) for k in r[0]['key']},'versions':{}})
 for e in list(edits)+['union','intersection']:
  f={'union':any,'intersection':all}.get(e,any)
  ret['versions'][e]={k:sum(f(v['versions'][h][k] for h in (edits if e not in edits else [e]))for v in r) for k in r[0]['versions']['IT'] if k!='id'}
 return ret
def census(rows):
 seg={k:score(v)for k,v in rows.items()if 'folio'in v}
 fr=sorted(set(q['face']for q in seg.values() if 'face'not in q['flag']))
 omit=[63,65,67,73,75,77,93,95]; selected=[k for k in seg if k not in omit]
 for k,v in seg.items():
  if v['flag']:continue
  s=code(rows[k]['cipher'])
  anchors=[]
  for f in fr:
   if f==v['face']:continue
   cand={t for ed in edits for t in stream(ed,f,*v['loc'])[1] if plain(t)}
   anchors.append((bool(cand),s in cand,any(s in a for a in cand)))
  v['control']=dict(zip(('exist','full','part'),map(sum,zip(*anchors))))
 ret=dict(hold=group_metrics([q for k,q in seg.items() if k>=67]),pilot=group_metrics([seg[63],seg[65]]),unread=group_metrics([seg[k]for k in selected]))
 for tag,keys in [('hold',[k for k in seg if k>=67]),('unread',selected)]:
  d=[seg[k]['control']for k in keys if not seg[k]['flag']]
  ret[tag]['control']={k:sum(w[k]for w in d)for k in d[0]}
  ret[tag]['distinctFaces']=len(fr)
 save('audit.json',{'summary':ret,'fields':seg});return ret
if __name__=='__main__':
 validate();w=get_tables(fitz.open(pdfpath));r=census(w);print(r['hold']);print(r['unread']['versions']['union'])
