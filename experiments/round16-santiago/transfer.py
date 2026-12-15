"""Transfer the frozen pairs; keep alternatives distinct from the primary H+P."""
from data import *
from historical import series,berg,firs
def groups():
 return [('HP_ivtff',sample('HP')),('HP_clean',sample('HP',clean=True)),('HP_dual',sample('HP',keep=dual)),('BS_ivtff',sample('BS')),('HP_parallel',sample('HP',panels=mapped))]
if __name__=='__main__':
 src=series(firs);b=series(berg)
 out={};g=groups()
 for i,(key,rows)in enumerate(g):
  out[key]={}
  for j,G in enumerate((CLAIMS,SPECIFIC)):
   r=evaluate(rows,src,G,seed=24752243+2*i+2+j)
   print(key,G,summarize(r))
   out[key]['_'.join(G)]=r
 with open('transfer.json','w')as f:json.dump(out,f,indent=2,sort_keys=True)
 with open('examples.json','w')as f:json.dump(pair_examples(dict(g,F=src,B=b)),f,indent=2,sort_keys=True)

