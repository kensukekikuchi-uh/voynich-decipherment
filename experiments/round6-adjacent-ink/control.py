"""Diplomatic vs normalized editorial tokenization. Direct visual checks are documented separately."""
from index import *
from PIL import Image
def annotate():
 doc=json.loads((P/'results.json').read_text());result={}
 for n in ('F219','F069','F001','F167'):
  rows,_=refr(n);file=triples.source('F167.xml')if n=='F167'else C/(n+'.xml')
  ref=ET.parse(file).getroot()
  tok={t.get('id'):t for t in ref.findall('token')};din={t.get('id'):t.get('utf')for t in ref.iter('tok_dipl')}
  out={};result[n]=out
  for side in ('left','right'):
   d=doc[n]['example'][side];R=next(k for k in rows if k.loc==d['loc'])
   T=list(dict.fromkeys(R.ed[d['first'][0]-1:d['last'][0]]));entries=[tok[k]for k in T]
   dipl=[x.get('utf')for t in entries for x in t.findall('tok_dipl')]
   anno=[x.get('utf')for t in entries for x in t.findall('tok_anno')]
   assert ''.join(dipl)==doc[n]['example']['letters']
   out[side]=dict(row=d['loc'],token_ids=T,dipl=dipl,anno=anno)
  out['same_annotated_tokens']=out['left']['anno']==out['right']['anno']
  print(n,out)
 s=json.dumps(result,sort_keys=True,indent=1,ensure_ascii=False)+'\n';path=P/'editor.json'
 if '--make'in sys.argv:path.write_text(s)
 else:assert s==path.read_text()
def small():
 for p in sorted(C.glob('F*-f*.jpg')):
  if '-sm'in p.name:continue
  im=Image.open(p);im.thumbnail((460,650));im.save(C/(p.stem+'-sm.jpg'))
if __name__=='__main__':
 if '--small'in sys.argv:small()
 annotate()
