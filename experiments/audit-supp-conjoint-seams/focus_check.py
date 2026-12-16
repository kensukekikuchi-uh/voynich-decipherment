#!/usr/bin/env python3
"""Quantify only the generator's display-time repeated border pixel coordinates."""
from collections import Counter
from fractions import Fraction
from pathlib import Path
import sys,csv

R=Path(sys.argv[1])
def table(name,key):
  with (R/name).open() as f:return {r[key]:r for r in csv.DictReader(f,delimiter='\t')}
G=table('GEOMETRY.tsv','canvas');S=table('sources.tsv','id')
groups={
'stain':('f10v','f15r','f11r',1200,2220),
'petal':('f33v','f40r','f34r',100,860),
'leaf':('f58v','f65r',None,690,1400),
'arm':('f76v','f83r','f77r',85,795),
'stream':('f78v','f81r','f79r',1660,2480)}
def interp(y,row):
  v=[int(row[k])for k in ('x_y0','x_third','x_twothirds','x_y1')]
  a,b=int(row['y0']),int(row['y1']); u=Fraction(3*(y-a),b-a)
  if u<=0:return Fraction(v[0])
  if u>=3:return Fraction(v[-1])
  n=u.numerator//u.denominator
  return v[n]+(u-n)*(v[n+1]-v[n])
print('focus\tface\tin_canvas_sample_positions\tarea_px\tpixel_x_out_of_canvas\tn_rows_clipped\tmax_actual_overstep_native_px')
for key,(l,r,o,lo,hi) in groups.items():
  for n,s in [(l,'V'),(r,'R')]+([(o,'R')] if o else []):
    H=620;W=383
    width=int(S[n]['width'])
    E=[Fraction((-530 if s=='V' else -150)*382+680*j,382)for j in range(W)]
    zs=Counter();mx=0
    for i in range(H):
      y=round(Fraction(lo*619+(hi-lo)*i,619))
      x=interp(y,G[n])
      clipping=0
      for d in E:
        k=round(x+d)
        if k<0 or k>=width:
          clipping+=1
          mx=max(mx,-k,k-width+1)
      zs[clipping]+=1
    N=sum(c*v for c,v in zs.items());T=H*W
    print(key,n,T-N,T,N,H-zs[0],mx,sep='\t')
