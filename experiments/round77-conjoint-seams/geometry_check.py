"""Descriptive transform of hand-bounded marks; not an automatic feature finder."""
import csv
from pathlib import Path
D=Path(__file__).resolve().parent
with open(D/'GEOMETRY.tsv') as f:
    geom={r['canvas']:r for r in csv.DictReader(f,delimiter='\t')}
def conv(canvas,a,b):
    g=geom[canvas]
    p,q=int(g['y0']),int(g['y1'])
    return tuple((int(y)-p)*100/(q-p) for y in (a,b))
if __name__=='__main__':
    print('id\tleft_percent\tright_percent\tabs_midpoint_delta_pp\trule_delta_1.5_pp\trule_delta_3_pp\tcomment')
    with open(D/'marks.tsv') as f:
        for r in csv.DictReader(f,delimiter='\t'):
            a=conv(r['left'],r['ly0'],r['ly1']); b=conv(r['right'],r['ry0'],r['ry1'])
            diff=abs(sum(a)-sum(b))/2
            print(r['id'],*(f'{lo:.2f}–{hi:.2f}' for lo,hi in (a,b)),f'{diff:.2f}',*(int(diff<=tol) for tol in (1.5,3.0)),r['stage'],sep='\t')
