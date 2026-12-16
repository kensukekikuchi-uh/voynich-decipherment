#!/usr/bin/env python3
"""Check fixed R78 geometry using exact fractions, then expose sensitivity, not a new fit."""
import csv
from fractions import Fraction as F
from itertools import product
from pathlib import Path
from hashlib import sha256
import sys

o, i, r, d = map(Path,sys.argv[1:5])
d.mkdir(exist_ok=True, parents=True)
def tab(p):
    with p.open(encoding='utf-8',newline='') as f:
        return list(csv.DictReader(f,delimiter='\t'))
def by(n,k):
    return {a[k]:a for a in tab(o/n)}
def save(n,cols,rows):
    with (d/n).open('w',encoding='utf-8',newline='') as f:
        w=csv.writer(f,delimiter='\t',lineterminator='\n')
        w.writerow(cols)
        w.writerows(rows)
def fstr(x,nd=2):
    return f'{float(x):.{nd}f}'
def bound(a,b,y):
    return (y-a)*100/(b-a)
def gapint(x,y):
    return max(F(0),x[0]-y[1],y[0]-x[1]),max(x[1]-y[0],y[1]-x[0])
def rng(a,b,y,eps):
    return sorted(bound(a+p,b+q,y) for p,q in product((-eps,eps),repeat=2))[::3]
def fine(x):
    return fstr(x,4)
fold=by('FOLDS.tsv','name')
ct=by('SCAN1.tsv','id')
assert len(fold)==19 and len(ct)==18
def pos(k):
    q=ct[k]
    b=fold['67'+q['side']+'-mid']
    a,z=F(b['y0']),F(b['y1'])
    py=F(int(q['y0'])+int(q['y1']),2)
    px=F(int(q['x0'])+int(q['x1']),2)
    ratio=(py-a)/(z-a)
    col=min(3,int(4*ratio)); mix=4*ratio-col
    line=lambda n:F(b['x_'+str(25*n)])
    ridge=(1-mix)*line(col)+mix*line(col+1)
    yy=bound(a,z,py)
    return a,z,py,px-ridge,yy
pr = {}
out=[]
for rr in tab(o/'positions.tsv'):
    cr,cv=rr['r_id'],rr['v_id']; x,y=pos(cr),pos(cv)
    gap=abs(x[4]-y[4]); residual=abs(x[3]+y[3])
    for k,v in [('r_y_pc',fstr(x[4])),('v_y_pc',fstr(y[4])),('r_x_delta',fstr(x[3],1)),
        ('v_x_delta',fstr(y[3],1)),('abs_y_diff_pc',fstr(gap)),('residual_x_mirror',fstr(residual,1)),
        ('pass_.75',str(int(gap<=F(3,4)))),('pass_1.5',str(int(gap<=F(3,2)))),('pass_3',str(int(gap<=3)))]:
        assert rr[k]==v,(rr,k,v)
    widths = [gapint(rng(*x[:3],e),rng(*y[:3],e)) for e in (8,16,32)]
    out.append((cr,cv,*map(fine,[x[4],y[4],gap, x[3],y[3],residual]),*[fine(z) for row in widths for z in row]))
    pr[(cr,cv)]=(x,y)
save('GEOMETRY-SENSITIVITY.tsv','r v r_pct v_pct y_residual_pp r_x_offset v_x_offset mirror_x_residual_px y_min_8px y_max_8px y_min_16px y_max_16px y_min_32px y_max_32px'.split(),out)
out=[]
for x,y in product(('R6','R7'),('V6','V7')):
    a,b=pos(x),pos(y)
    out.append((x,y,*map(fine,[abs(a[4]-b[4]),abs(a[3]+b[3])]),
        ('matching long' if x=='R6' else 'matching short') if x[-1:]==y[-1:] else 'different long/short; same raw side'))
save('APERTURE-CONTROLS.tsv',('r','v','y_gap_pp','mirror_x_residual_px','physical_class'),out)

outline=[]
for row in tab(o/'dulov-positions.tsv'):
    u=F(row['x_author']); a,b=8,828
    rat=lambda s,t:(t-u)/(t-s)
    v=rat(a,b)*100
    allv=[100*rat(a+da,b+db) for da,db in product((-8,8),repeat=2)]
    assert (row['pct_main'],row['pct_if_ends_pm8px_min'],row['pct_if_ends_pm8px_max']) == tuple(map(fstr,[v,min(allv),max(allv)]))
    k=[]
    for s in 'rv':
        f=fold['67'+s+'-mid']
        base,top=F(f['y0']),F(f['y1'])
        q=base+(top-base)*v/100
        assert row['y67'+s]==str(round(q))
        k.append(round(q))
    status=[]
    for id in row['preseen_candidate'].split('/'):
        if id=='none':
            status+=['NA','NA','NA']; continue
        c=ct[id]; start,stop,_,_,w=pos(id)
        enclosed=min(allv)<=w<=max(allv)
        yr=[bound(start,stop,F(c['y0'])),bound(start,stop,F(c['y1']))]
        intersects=yr[0]<=max(allv) and yr[1]>=min(allv)
        status+=[fine(w),str(int(enclosed)),str(int(intersects))]
    outline.append((row['id'],row['x_author'],fstr(v),fstr(min(allv)),fstr(max(allv)),*k,row['preseen_candidate'],*status))
save('DULOV-CORRESPONDENCE-CHECK.tsv',
     'id figure_x mapped_pct mapped_min_pct mapped_max_pct r_y_native v_y_native descriptive_comparison r_box_centre_pct r_centre_in_range r_box_intersects v_box_centre_pct v_centre_in_range v_box_intersects'.split(),outline)
rs=[]
for src in ['SOURCES.tsv','PRODUCED.tsv']:
    for line in tab(o/src):
        p=(i if src=='SOURCES.tsv' else r)/line['file']
        observed=sha256(p.read_bytes()).hexdigest()
        assert observed==line['sha256'],p
        rs.append((src,line['file'],line['sha256'],observed,p.stat().st_size,'exact'))
save('SOURCE-REPLAY-CHECK.tsv',('manifest','file','expected_sha256','actual_sha256','bytes','status'),rs)
