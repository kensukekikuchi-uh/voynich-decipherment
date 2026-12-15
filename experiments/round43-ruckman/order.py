"""Diagnostic control only: intervention before generation vs authentic Latin paragraphs in clear."""
from witness import *
def groups(chunks):
 out=[]
 for ws,pos in chunks:
  gs=defaultdict(list)
  for i,w in enumerate(ws):gs[len(w)].append(i)
  out.append([idx for idx in gs.values() if len(idx)>1])
 return out
def perturb(chunks,gs,rng):
 ret=[]
 for (ws,pos),idxs in zip(chunks,gs):
  nw=ws.copy()
  for idx in idxs:
   x=[ws[i] for i in idx];rng.shuffle(x)
   for j,i in enumerate(idx):nw[i]=x[j]
  ret.append((nw,pos))
 return ret
def stats(chunks):
 st=scan(chunks)
 hits=sum(st['agreements'].get(p,0) for p in ('est a a','est us us','est um um','sunt ae ae','sunt i i'))
 return [hits]+[st['counts'][k] for k in ('seven','fixedseven','short')]
def changed(x,y):
 return sum(a!=b for (aa,_),(bb,_) in zip(x,y) for a,b in zip(aa,bb))
def summary(rows,base):
 out=[]
 for obs,col in zip(base,zip(*rows)):
  seq=sorted(col)
  eqplus=sum(v>=obs for v in seq)
  out.append(dict(actual=obs,n=len(seq),mean=round(sum(seq)/len(seq),5),median=seq[len(seq)//2],range=[seq[0],seq[-1]],null_ge=eqplus,diagnostic_upper_plus1=round((1+eqplus)/(1+len(seq)),5)))
 return out
def experiment():
 assert os.environ.get('PYTHONHASHSEED')=='0'
 pg,seq,loc,g=ivtff();pre,suf,*_=valid(seq)
 model=Beam(corpus()[0]);features={w:parts(w,pre,suf) for w in set(seq)}
 native=[(ws,loc[f])for f,ws in list(pg.items())[:10]]
 def gen(chunks):return [(model.decode([features[w] for w in ws]),pos) for ws,pos in chunks]
 baseline=gen(native)
 assert all(digest(ws)==json.load(open('main.json'))['checks'][f]['output_hash'] for (ws,_),f in zip(baseline,pg))
 hist=list(paragraphs(zipfile.ZipFile(root/'m26alc.zip').read('alcorpus_0.4.0/Abeng_SimplMed_la.xml')))
 assert len(hist)==556 and stats(hist)==[61,61,0,164]
 a,b=groups(native),groups(hist)
 observed=stats(baseline)+stats(hist)
 assert observed[:4]==[5,7,3,32]
 rows=[]
 for r in range(1,200):
  new=perturb(native,a,random.Random(43000+r))
  orig=perturb(hist,b,random.Random(44000+r))
  syn=gen(new)
  rows.append(stats(syn)+stats(orig)+[changed(native,new),changed(baseline,syn),changed(hist,orig)])
 return dict(labels=['generated_agree','generated_seven','generated_fixedseven','generated_short','historical_agree','historical_seven','historical_fixedseven','historical_short','native_changed','generated_changed','historical_changed'],
             summaries=summary(rows,observed),changed_means=[round(sum(y)/len(y),4) for y in list(zip(*rows))[-3:]],rows=rows)
if __name__=='__main__': print(json.dumps(experiment(),indent=1,sort_keys=True))
