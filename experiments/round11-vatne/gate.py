"""Phased entry check; reads only folio, genus and primary columns, not decoded or modern RHS names."""
from pathlib import Path
from collections import Counter,defaultdict
import fitz,re,json,os,unicodedata,hashlib
D=Path(os.environ.get('VATNE_INPUT','/tmp/vm-units/vatne'))
urls={"key.pdf":"https://crackingthevoynichcipher.com/wp-content/uploads/2022/10/1_cracking_the_voynich_-cipher_siv_bugge_vatne_2022-1.pdf","list.pdf":"https://crackingthevoynichcipher.com/wp-content/uploads/2022/10/6_a_list-of_the-_plant_names_in_the_voynich_manuscript_siv_bugge_vatne_2022.pdf","syon.pdf":"https://syonabbeysociety.wordpress.com/wp-content/uploads/2021/07/herbal-a-final-text-jan-2020-with-images-1.pdf"}
def norm(s):
 s=''.join(c for c in unicodedata.normalize('NFD',s.lower()) if not unicodedata.combining(c))
 return s.replace('j','i').replace('v','u')
def t(s):return norm(s.strip(' .;,:\t\n'))
def one(s):
 w=t(s)
 return w if re.fullmatch('[a-z]+',w)else None
def cells(f,lo,hi):
 doc=fitz.open(D/(f+'.pdf'))
 for j in range(lo,hi+1):
  page=doc[j-1];grid=(51,86) if f=='list' else (142,241)
  cuts=sorted({round(d['rect'].y0,1)for d in page.get_drawings() if (round(d['rect'].x0),round(d['rect'].x1))==grid and d['rect'].height<.9 and d['rect'].width>30})
  if f=='list' and j==20 and not cuts:continue # colophon only
  assert len(cuts)>=2,(f,j,cuts)
  # Discard forbidden columns and work from printed table cell order only.
  lines=[]
  for b in page.get_text('dict')['blocks']:
   for l in b.get('lines',[]):
    x,y,x1,y1=l['bbox'];z=''.join(a['text']for a in l['spans']).strip()
    if not z:continue
    if f=='list':
     c=0 if 51<=x<86 else 1 if x>=667 else None
    else:c=0 if 72<=x<141 else 1 if 141<=x<240.9 else 2 if 240.9<=x<340 else None
    if c is not None:lines.append((c,(y+y1)/2,x,z))
  lines.sort()
  for n,(a,b) in enumerate(zip(cuts,cuts[1:])):
   r=[[]for _ in range(3)]
   for c,y,x,z in lines:
    if a<=y<b:r[c].append(z)
   yield j,n,r
def list_data():
 v={};extra=[]
 for j,i,(f,mod,_)in cells('list',2,20):
  if not f or f==['Folio']:continue
  if not re.fullmatch(r'\d+[rv]\d?',f[0])or not mod:
   extra.append((j,i,f));continue
  if f[0]in {'1v','2r','2v','3r'}:continue
  # Deliberately inclusive upper bound: first alphabetic component independent of species.
  ms=re.findall('[A-Za-z]+',mod[0])
  if not ms:
   extra.append((j,i,f));continue
  v[(j,i)]=(f[0],t(ms[0]))
 return v,extra
def syon():
 groups=[];links=[];g=None;oldj=0;numbered=0;marked=0
 for j,n,(num,be,br)in cells('syon',87,216):
  if oldj!=j:g=None;oldj=j
  if len(num)!=1 or not re.fullmatch(r'[0-9]+\.?',num[0]):
   g=None;continue
  numbered+=1
  b=' '.join(be);a=' '.join(br)
  if 'Π'in b:
   marked+=1;g=None
   if not b.startswith('Π'):continue
   h=one(b[1:]);m=one(a.split(',')[0])
   if h and m==h:
    g=(h,j,num[0]);groups.append(g)
   continue
  if g:
   h,pg,no=g
   q=one(b);r=one(a)
   if q and r and min(len(q),len(r))>=3 and q!=h and r!=h:
    links.append((g,j,num[0],q,r));g=None
 return groups,links,dict(numbered=numbered,marked=marked)
def base():
 v,rest=list_data();g,links,c=syon()
 heads=Counter(x[0]for x in g);paired=Counter(x[0][0]for x in links);genera=Counter(x[1]for x in v.values())
 eligible=set(genera)&set(heads);usable=set(genera)&set(paired)
 unique=[x for x in usable if genera[x]==paired[x]==1]
 return dict(rows=len(v),unsorted=rest,dict_genera=len(genera),headgroups=len(g),aliases=len(links),overlap_heads=len(eligible),overlap_with_alias=len(usable),unique_overlap=len(unique),**c),v,g,links,eligible,usable

def broad(genera):
 # Exploratory extraction audit, not a looser scoring route: include compounds or
 # alternatives anywhere in both cells of the same marked row even without a clean number.
 a=[]
 for j,n,(nm,b,r)in cells('syon',87,216):
  b=' '.join(b)
  if 'Π'not in b:continue
  common=set(re.findall('[a-z]+',norm(b))) & genera & set(re.findall('[a-z]+',norm(' '.join(r))))
  if common:a.append((j,n,len(common)))
 return a
def main():
 a,vs,groups,links,pre,post=base()
 assert pre=={'centaurea','leuisticum'}and not post and len(pre)<8
 h={x:{'vatne':[dict(pdf_page=j,table_row=i,folio=f)for(j,i),(f,g)in vs.items()if g==x],'syon':[dict(pdf_page=j,printed_line=k)for t,j,k in groups if t==x]}for x in sorted(pre)}
 data={'status':'NO_ENTRY','threshold':8,'sources':{k:dict(sha256=hashlib.sha256((D/k).read_bytes()).hexdigest(),url=u)for k,u in urls.items()},'stages':a,'head_links':h,'audit_only_liberal_row_intersections':broad(set(z[1]for z in vs.values()))}
 b=json.dumps(data,ensure_ascii=False,indent=1,sort_keys=True)+'\n'
 p=Path('gate.json')
 if p.exists():assert p.read_text()==b
 else:p.write_text(b)
 print({k:v for k,v in a.items()if k!='unsorted'})
 print('Audit loose rows',len(data['audit_only_liberal_row_intersections']))
if __name__=='__main__':main()

