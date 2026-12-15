#!/usr/bin/env python3
"""Second count, via disjoint digit assignments and signed polynomial moments.
No main test imports, photographic vocabulary fitting, or exhaustive permutation.
Verify all label evidence from files and emit a proof of the maximum collision.
"""
from pathlib import Path
from collections import Counter,defaultdict
from itertools import product
from math import factorial,comb
import os,re,json,sys
def pairread(path):
    dd={}
    for row in path.read_bytes().splitlines():
        if not row.startswith(b'<f') or b'Lf>' not in row:continue
        a,b=row.decode('latin1').split('>',1)
        if not a.endswith('Lf'):continue
        label=a[1:].split(',')[0]
        if not re.match('f(?:99|10[0-2])[rv]',label):continue
        if label.split('.')[0]=='f100r':continue
        b=re.sub(r'<(?:!.*?|%|\$)>','',b).strip()
        dd[label]=b
    return dd

table={'1':'o','2':'mr','3':'ietkf','4':'l','5':'a','6':'n','7':'CSs','8':'d','9':'y'}
inverse={x:y for y,xx in table.items() for x in xx}
def unit(s,mode):
    if not s.isalpha() or not s.isascii() or not s.islower():return
    s=re.sub(r'c[fkpt]h','!',s).replace('sh','S').replace('ch','C')
    if len(s)<4 or len(s)>12:return
    if mode!='wide' and any(x not in inverse for x in s):return
    return tuple('12' if x=='r' and mode!='strict' else inverse.get(x,'*') for x in s)
def conjunction(left,right):
    d=dict(left)
    for k,v in right:
        if k in d and d[k]!=v:return
        d[k]=v
    if len(d)!=len(set(d.values())):return
    return tuple(sorted(d.items()))

def expand(goal,seen):
    # Generate partial maps from plaintext digits to chart digits.
    if len(goal)!=len(seen):return
    # '*' permits *any* digit (one cell only), hence imposes no equality.
    for trial in product(*seen):
        a=conjunction((),zip((x for x,z in zip(goal,trial) if z!='*'),(z for z in trial if z!='*')))
        if a is not None:yield a
def row_policy(cubes):
    # Signed union characteristic function, with duplicates absorbed.
    # P_(A or B) = P_A + P_B - P_(A and B)
    row=Counter()
    for b in sorted(cubes):
        pending=Counter({b:1})
        for a,v in row.items():
            j=conjunction(a,b)
            if j is not None:pending[j]-=v
        row.update(pending)
        row=Counter({a:v for a,v in row.items() if v})
    return row
def check(raw,reg,mode,verso):
    seen={k:unit(s,mode) for k,s in raw.items() if not verso or k.startswith('f100v.')}
    seen={k:s for k,s in seen.items() if s}
    hist=Counter()
    witnesses={}
    for k,v in seen.items():
        cubes=defaultdict(set)
        for r in reg:
            targets=[r['H']]
            if mode=='wide' and r['H_us']:targets.append(r['H'][:-1]+'84')
            for goal in targets:
                for q in expand(goal,v):cubes[q].add(r['id'])
        if cubes:witnesses[k]=cubes
    # Product over rows of (1+x*rowHit) for each key. Store sparse polynomial
    # indexed by available partial digit assignments. The weight for a partial
    # assignment of m digits is exactly (9-m)! complete keys.
    poly=Counter({(0,()):1})
    for k,cubes in witnesses.items():
        row=row_policy(cubes)
        nxt=poly.copy()
        for (deg,a),count in poly.items():
            for b,weight in row.items():
                q=conjunction(a,b)
                if q is not None:nxt[deg+1,q]+=weight*count
        poly=Counter({a:v for a,v in nxt.items() if v})
    moments=Counter()
    for (j,u),z in poly.items():moments[j]+=z*factorial(9-len(u))
    for k in range(max(moments),-1,-1):
        hist[k]=moments[k]-sum(num*comb(i,k) for i,num in hist.items())
    assert min(hist.values())>=0 and sum(hist.values())==factorial(9)
    full=defaultdict(set)
    for k,c in witnesses.items():
        for a,ids in c.items():
            if all(x==y for x,y in a):full[k]|=ids
    return dict(n=len(seen),proposed=len(full),individually_possible=len(witnesses),
                partialKeyCounts={k:len(v) for k,v in witnesses.items()},
                moments=dict(moments),histogram={k:v for k,v in hist.items() if v},
                one_or_more_regs={k:sorted(set().union(*v.values())) for k,v in witnesses.items()})
def main():
    root=Path(os.environ.get('VM_ROOT','..'))
    z=pairread(root/'ZL3b-n.txt');i=pairread(root/'structure'/'IT2a-n.txt')
    c={k:v for k,v in z.items() if k in i and i[k]==v}
    reg=json.loads(Path('register.json').read_text())
    report={}
    for tag,rows in [('ZL',z),('IT',i),('same',c)]:
        for mode in ('primary','wide','strict'):
            for vs in (False,True):
                q=tag+'_'+mode+'_'+('f100v' if vs else 'non100r')
                report[q]=check(rows,reg,mode,vs)
    # Compare only after deriving all outputs.
    other=json.loads(Path('results.json').read_text())['projections']
    assert set(report)==set(other)
    for k,value in report.items():
        for fld in ('n','proposed','histogram'):assert json.loads(json.dumps(value[fld]))==other[k][fld],(k,fld,value[fld],other[k][fld])
    s=json.dumps(report,indent=1,sort_keys=True)+'\n'
    if '--check' in sys.argv:assert s==Path('proof.json').read_text()
    else:Path('proof.json').write_text(s)
    print(len(report),'whole histograms agree; primary:',report['same_primary_non100r'])
if __name__=='__main__':main()

