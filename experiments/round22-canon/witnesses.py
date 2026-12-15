"""Verify plate locations, selected types and table row counts. No medicine transcription."""
from crib import *
from PIL import Image
import fitz
def witnesses():
 lock();lock('LOCK2')
 v=read('readers.json')
 def score(seq,controls):
  return {'exact':[i for i,b in enumerate(controls,1)if b!='-' and seq[i-1]==b],'ambiguous':[i for i,b in enumerate(controls,1)if b!='-' and seq[i-1]=='?'],'other':[i for i,b in enumerate(controls,1)if b!='-' and seq[i-1] not in (b,'?')]}
 ctrls=''.join(row[-1][-1].replace('?','-')for row in read('chart.json'));assert ctrls=='-xxrrxxr-r'
 tails=''.join({'y':'Y','a':'N'}.get(row[-1][-1],'-')for row in read('notes.json'));assert tails=='N-N-NYYY'
 out={'type control':{},'downstroke control':{}}
 for who,values in v.items():
  t=values['r_x'];u=values['down'];assert len(t)==len(ctrls)and len(u)==len(tails)
  out['type control'][who]=[score(t,ctrls),[t[0],t[8]]]
  out['downstroke control'][who]=[score(u,tails),u[3]]
 for k in read('sources.json'):source(k)
 coords={'m22ia0-327.jpg':[2820,2340,3130,2436],'m22ia1-483.jpg':[704,400,912,445],'1006106.jpg':[280,370,1120,595],'1006188.jpg':[505,1399,810,1530],'1006222.jpg':[1540,2630,1840,2880]}
 if '--extract' in sys.argv:
  (D/'crops').mkdir(parents=True,exist_ok=True)
  for f,b in coords.items():Image.open(source(f)).crop(b).save(D/'crops'/(f+'.png'))
 out['crops']=coords
 doc=fitz.open(source('m22mach.pdf'))
 def lines(i,a,b):
  q={}
  for x,y,_,_,t,*_ in doc[i-1].get_text('words'):
   if a<=y<=b and x<154:q.setdefault(int(y),[]).append(t)
  return [' '.join(q[j])for j in sorted(q)]
 groups=[lines(4,110,760)+lines(5,78,93),lines(5,193,758),lines(6,110,760)+lines(7,79,170)]
 assert [len(x) for x in groups]==[26,22,29]
 assert groups[0][1]=='tararis'and groups[1][-1]=='caeruleus'
 z=list(stream('ZL',{'f17r'}));assert len(z)==12
 out['rows_per_paragraph']=[{'paper rows':len(rows),'ZL_straight':sum(len(tokens(t,'full'))for *_,t in z[j:k]),'ZL_allweakcut':sum(len(tokens(t,'cut'))for *_,t in z[j:k])}for rows,(j,k)in zip(groups,[(0,3),(3,6),(6,12)])]
 return out
if __name__=='__main__':
 val=witnesses();save('witnesses.json',val);print(val)
