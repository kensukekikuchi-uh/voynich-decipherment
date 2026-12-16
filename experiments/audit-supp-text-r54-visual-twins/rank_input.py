#!/usr/bin/env python3
"""Lower and upper fixed-point log bounds from Python Decimal (correctly rounded ln)."""
import sys,json,math
from decimal import Decimal,localcontext,ROUND_FLOOR
S=10**15
v=json.load(open(sys.argv[1]))
def w(N,d):
    ds=[]
    for p in (95,120):
        with localcontext() as ctx:
            ctx.prec=p
            a=(Decimal(N).ln()-Decimal(d).ln())**2
            # The exact integer inputs are small; ln(N), ln(d) < 6 here.
            # Correct rounding error of all 4 arithmetic steps is < 10^-(p-5).
            b=Decimal(10)**(-(p-15))
            lo=((a-b)*S).to_integral_value(rounding=ROUND_FLOOR)
            hi=((a+b)*S).to_integral_value(rounding=ROUND_FLOOR)
            assert lo==hi,(N,d,lo,hi)
            ds.append(int(lo))
    assert ds[0]==ds[1]
    return ds[0]
a={d:w(v['N'],d) for d in range(1,46)}
print(len(v['scenarios']))
for q in v['scenarios']:
    t=q['ids'];print(q['name'],len(t),int(q['restricted']))
    for i in t:print(q['equiv'][i],ord(q['classes'][i]))
    for i in t:
        for j in t:
            w,s,h,d=q['matrix'][i][j]
            print(sum(a[n]for n in d),w,s,h,len(d),*d)
