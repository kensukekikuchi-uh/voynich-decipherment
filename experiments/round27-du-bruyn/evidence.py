"""Read data only. Pass VM_DU=directory containing both PDFs and main.tex; require poppler pdftotext."""
from pathlib import Path
import os,hashlib,re,subprocess,json
R=Path(os.environ.get('VM_ROOT',Path(__file__).resolve().parent.parent))
D=Path(os.environ.get('VM_DU',Path(__file__).resolve().parent.parent/'du'))
def digest(x):return hashlib.sha256(x).hexdigest()
def checked(p,h):
 x=p.read_bytes()
 assert digest(x)==h,(p,digest(x))
 return x

def source():
 t=checked(D/'main.tex','d13cc44d2ffcd0bbfa6f3afcde6039fbcfc314a0d9cf2acdc04627e9e11a60aa').decode()
 def pdf(p,h):
  checked(p,h)
  return subprocess.check_output(['pdftotext','-layout',str(p),'-']).decode().split('\f')
 v1=pdf(D/'Voynich_du_Bruyn_2025.pdf','18d3024fbd5c1868961e8eac7a4eb8e5211cb2d7346313645f84053c5a2af6c2')
 p=D/'Voynich_du_Bruyn_2025 V2.pdf'
 if not p.is_file():p=D/'Voynich_du_Bruyn_2025%20V2.pdf'
 v2=pdf(p,'06972a388a20cdeb94300772f01b21e79b2c554c9212f3a506fa638e6c36e15f')
 assert len(v1)==11 and len(v2)==23
 shots=[re.search(r'^f1r: ([a-z ]+)\n',x,re.M).group(1).split() for x in [t,v1[2],v2[2]]]
 assert shots[0]==shots[1]==shots[2] and len(shots[0])==4
 idf=[dict(re.findall(r'^ *([a-z]+)(?: *&)? +(0\.\d\d\d) ',x,re.M)) for x in [t,v1[2],v2[2]]]
 assert idf[0]==idf[1]==idf[2] and len(idf[0])==10
 assert 'number of blocks' in t and 'number of blocks' in v1[2]
 a1=re.findall(r'\\textbf\{Folio (\d+[rv])\}[^\n]+\n\\texttt\{([a-z ]+)\}',t)
 a2=[]
 for page in v2[12:20]:
  for m in re.finditer(r'\nFolio (\d+[rv])\s+.+?\n((?:.+\n)+)',page):
   folio,block=m.groups();lines=block.splitlines();w=lines[0].index('→')
   a2.append((folio,' '.join(x[:w].strip()for x in lines if x[:w].strip())))
 assert a1==a2 and len(a1)==32
 assert a2[0][1].split()==shots[0] and a2[5][1] in v2[8]
 return idf[0],[('f1r',shots[0])]+[('f'+f,t.split())for f,t in a2]

def yale(rows):
 y=json.loads(checked(R/'calendar/yale-manifest.json','317d58fd9ea90392a83d9858a91eada3d0b41416a3c835857dc0154bd123a309'))
 labels=[(s['label']['none'][0],s['id'].split('/')[-1])for s in y['items']]
 matches={f:[(i,label,n) for i,(label,n)in enumerate(labels,1) if re.search(r'(?<!\d)'+f[1:]+r'\b',label)] for f,w in rows}
 return dict(manifest=y['id'],hits=matches,absent_labels_only=[k for k,m in matches.items() if not m],pairs=[labels[j:j+2]for j,l in enumerate(labels)if l[0]in ('11v','58v')])
if __name__=='__main__':
 idf,rows=source();print(idf,len(rows));print(yale(rows)['absent_labels_only'])

