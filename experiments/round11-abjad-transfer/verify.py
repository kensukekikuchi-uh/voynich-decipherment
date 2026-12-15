"""Rebuild the rank targets independently from both published text layers.
Use one coordinate-ordered line per row. No dependence on blind reader files.
"""
from native import *
import PIL
def get(doc):
 result={}
 for pno in [34,35]:
    p=doc[pno-1];sep=sorted(set(round(x['rect'].y0,1) for x in p.get_drawings() if x['rect'].height<1 and x['rect'].x0<123<x['rect'].x1))
    rows=collections.defaultdict(list)
    for x,y,u,v,w,*_ in p.get_text('words'):
        n=bisect.bisect(sep,(y+v)*.5)
        if 259<(x+u)*.5<323 and 0<n<len(sep):rows[n].append((x,y,w))
    for n,row in rows.items():
        first=min(y for x,y,w in row)
        col=''.join(w for x,y,w in sorted(row,reverse=True) if abs(y-first)<1).split('=')[0]
        values='.'.join(CODES[x] for x in unicodedata.normalize('NFKC',col) if unicodedata.category(x)!='Mn')
        result[f'{pno}.{n:02d}']=values
 return result
def main():
 root=Path(sys.argv[1])
 for line in (HERE/'PREDICTION.sha256').read_text().splitlines():
    expect,name=line.split()
    assert sha((HERE/name).read_bytes())==expect
 t={z['id']:z['abjad'] for z in csv.DictReader((HERE/'targets.tsv').open(),delimiter='\t')}
 for n,d in [('v1',source(root/'11180632.pdf')),('v3',revision(root/'11206387.pdf',False))]:
    got=get(d)
    assert got==t
    print(n,len(got),'complete rank targets checked by text layer')
 v=run(root,False)
 assert v==json.loads((HERE/'native.json').read_text())
 print('native diagnostics reproduced')
 print('Python',sys.version.split()[0],'fitz',fitz.VersionBind,'Pillow',PIL.__version__,'numpy',np.__version__)
if __name__=='__main__':main()
