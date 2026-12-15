"""Exploratory stress test of the spacing threshold after the main contrast."""
from score import *
def vary(bad):
 out={}
 for threshold in (25,50,75,100,125,150):
  counts=[];uncovered=0
  for k in TARGET:
   g=LINES[k];m=st.median(x[3] for x in g if x[3] is not None);n=0
   for i,(line,y,fy,e,t,a) in enumerate(g):
    valid=t or not y or a!=0 or not i or g[i-1][0] in bad[k] or g[i-1][0]!=line-1 or g[i-1][3] is None or m-g[i-1][3]>=threshold
    n+=int(bool(valid))
   counts.append(n);uncovered+=max(0,len(STARS[k])-n)
  out[str(threshold)]=dict(slots=counts,uncovered=uncovered)
 return out
if __name__=='__main__':
 x=vary(json.loads(Path('completeness.json').read_text())['uncertain'])
 Path('widths.json').write_text(json.dumps(x,indent=2)+'\n')
 print(x)
