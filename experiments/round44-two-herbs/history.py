"""Trace the source of the scoring edge. Only mutate the local reimplementation."""
import zipfile
import passage,features
from passage import *
from witness import paragraphs
from xml.etree import ElementTree as ET
def tagtrain():
 calls=[];old=features.instance
 def label(r,name,base):
  w=old(r,name,base);calls.append((name,w));return w
 try:
  features.instance=label
  text,cuts=features.corpus()
 finally:features.instance=old
 assert text==T0
 first=cuts[2];tags=['base']*first;detail=[]
 for name,arr in calls:
  assert T0[first:first+len(arr)]==arr
  tags.extend([name]*len(arr))
  detail.extend(dict(name=name,word_i=i+1,template_begin=first+1,template_end=first+len(arr))for i in range(first,first+len(arr))if T0[i:i+2]==['quia','achillea'])
  first+=len(arr)
 assert len(tags)==len(T0)
 return tags,detail,Counter(n for n,t in calls)
S=dict(freq.most_common(1001))
def matrix(pairs):
 m=defaultdict(Counter)
 for a,b in pairs:
  if a in S and b in S:m[a][b]+=1
 t={(x,y):cnt/sum(counts.values())for x,counts in m.items()for y,cnt in counts.items()}
 return t,dict(n=sum(sum(g.values()) for g in m.values()),n_quia=sum(m['quia'].values()),n_achillea=sum(m['achillea'].values()),qa=m['quia']['achillea'],ac=m['achillea']['coque'])
def adjust(m=None,near=False):
 ot=passage.trans;oc=passage.context
 def cap(i,state):
  a,b,x,y=oc(i,state)
  if a!=None and i-a>3:a=x=None
  if b!=None and b-i>3:b=y=None
  return a,b,x,y
 try:
  if m!=None:passage.trans=m
  if near:passage.context=cap
  r=passage.run()
  return dict(exact=r['exact'],specific={f:[(a['position'],a['final'])for a in d] for f,d in r['details'].items()})
 finally:passage.trans=ot;passage.context=oc
def groups(src,heads):
 # Keep line and page markers in the nonchosen group outside words.
 tree=ET.fromstring(src);body=tree.find('.//{*}body')
 for a in body.iter():
  tag=a.tag.split('}')[-1]
  if tag in ('p','head'):a.tag='p' if (tag=='head')==heads else 'out'
 return list(paragraphs(ET.tostring(tree)))
def tests(ws):
 cnt=Counter();first={};watch=['achillea','millefolium','millefolii','ruta','rutae','ortu','quia','coque']
 for group,pos in ws:
  cnt.update(group)
  for w,p in zip(group,pos):
   if w in watch:first.setdefault(w,p)
 byskel={}
 for sk in ('K-L','R-T'):
  words=[w for w in cnt if re.fullmatch('[a-z]+',w)and latin(w)==sk]
  byskel[sk]=dict(types=len(words),tokens=sum(cnt[w]for w in words),top=sorted(((cnt[w],w)for w in words),reverse=True)[:6])
 return dict(tokens=sum(cnt.values()),groups=len(ws),frequency={w:cnt[w]for w in watch},first=first,skeletons=byskel)
def main():
 names,edges,nt=tagtrain()
 orig,op=matrix(zip(T0,T0[1:]));assert orig==trans
 masked,mp=matrix((a,b)for a,b,x,y in zip(T0,T0[1:],names,names[1:])if '_template_recipe_first' not in (x,y))
 out=dict(form_sources=edges,template_calls=nt,baseline=op,drop_edges=mp,drop_decode=adjust(masked),local_decode=adjust(near=True))
 z=root/'m26alc.zip'
 assert hashlib.sha256(z.read_bytes()).hexdigest()=='6600b39f7264ed136659e36bccef6ffa88faef49177baaa02a17f5bf74df70f1'
 with zipfile.ZipFile(z)as raw:
  for name in ('Abeng_SimplMed','Avic_Canon'):
   xml=raw.read('alcorpus_0.4.0/'+name+'_la.xml')
   body=groups(xml,False);head=groups(xml,True)
   m,p=matrix((a,b)for g,pos in body for a,b in zip(g,g[1:]))
   out[name]=dict(sha256=hashlib.sha256(xml).hexdigest(),prose=tests(body),heading=tests(head),transitions=p,substitute=adjust(m))
 return out
if __name__=='__main__':print(json.dumps(main(),ensure_ascii=False,sort_keys=True,indent=2))
