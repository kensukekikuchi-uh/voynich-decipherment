#!/usr/bin/env python3
"""Compare cipher collaborator's pinned C++ program to enumerating every interval independently."""
from audit import z_greedy
import argparse
import hashlib
import json
from pathlib import Path
import random
import subprocess
import tempfile

HERE = Path(__file__).resolve().parent

def scenarios():
    rng=random.Random(871483)
    cases=[]
    for s in ['a','ab','aaa','abaaaab','aabaaaab','abaabaaaaabbaa',
              'a'*52,'ab'*46,'abcab'*11+'aba','aba'*16+'abb'+'aba'*3,
              'āçλ āçλ💡āçλ āçλ♡āçλ💡ā','\ufe00\u0400\ufeff'*11+'a','â'*12+'b'*39+'â'*21]:
        cases.append(s)
    for n in range(2,64):
        alphabet='abcdefgh'[:2+n%7]
        if n%3==0:
            s=''.join(rng.choice(alphabet) for _ in range(n))
        else:
            seed=''.join(rng.choice(alphabet) for _ in range(1+n%6))
            s=(seed*(1+n//len(seed)))[:n]
            i=rng.randrange(n)
            s=s[:i]+rng.choice(alphabet)+s[i+1:]
        cases.append(s)
    return cases

def requests(n,num=18):
    rng=random.Random(27409+n)
    reqs=[(x,k,l) for x in (1,n,n+1,3*n+10) for k,l in ((0,0),(1,0),(0,1),(n,n),(1,n),(n,1))]
    reqs.extend((rng.randint(1,2*n+2),rng.randint(0,n),rng.randint(0,n)) for _ in range(num))
    return reqs

def test(exe):
    checked,wins,zero_at0,totalfloor,large=0,0,0,0,0
    for s in scenarios():
        n=len(s)
        # Reproducibly assign values right across the packed integer width, including exact limits 0 and max.
        used=sorted(set(s)); code={c:((1<<20)-1)*i//max(1,len(used)-1) for i,c in enumerate(used)}
        seq=[code[c] for c in s]
        starts=[[(z_greedy(s[i:j]),z_greedy(s[i:j][::-1])) for j in range(i+1,n+1)] for i in range(n)]
        reqs=requests(n)
        inp='\n'.join([f'{n} {len(reqs)}',' '.join(map(str,seq)),*(' '.join(map(str,q)) for q in reqs)])+'\n'
        response=subprocess.run([str(exe)],input=inp,text=True,capture_output=True,check=True)
        lines=response.stdout.splitlines()
        assert len(lines)==len(reqs),(s,len(lines),len(reqs))
        large=max(large,n)
        for (srcN,F,B),ln in zip(reqs,lines):
            got=list(map(int,ln.split()))
            max_f=max((k+1 for row in starts for k,(f,b) in enumerate(row) if f<=F),default=0)
            max_b=max((k+1 for row in starts for k,(f,b) in enumerate(row) if b<=B),default=0)
            hits=[(k+1,i) for i,row in enumerate(starts) for k,(f,b) in enumerate(row) if f<=F and b<=B]
            expected=max(hits,key=lambda p:(p[0],-p[1])) if hits else (0,-1)
            if not hits and got[:2]==[0,0]:
                zero_at0+=1  # file initializes at=0; no actual witness when best=0
            else:
                assert got[:2]==list(expected),('max mismatch',s,srcN,F,B,got,expected)
            assert got[2:4]==[max_f,max_b],('single direction mismatch',s,srcN,F,B,got,max_f,max_b)
            floors=[]
            for pct in [75,80,90,100,120]:
                d=(srcN*pct+99)//100
                if d>n:
                    continue
                pairs=[(i,starts[i][d-1]) for i in range(n-d+1)]
                both=[i for i,(f,b) in pairs if f<=F and b<=B]
                left=min((f,i) for i,(f,b) in pairs)
                right=min((b,-i) for i,(f,b) in pairs)
                floors.extend([d,len(both),min(both,default=-1),*left,right[0],-right[1]])
                totalfloor+=1
            assert got[4]*7==len(floors) and got[5:]==floors,('floor mismatch',s,srcN,F,B,got,floors)
            checked+=1
            wins+=bool(hits)
    return {'comparator_strings':len(scenarios()),'max_comparator_length':large,'requests_exact':checked,
            'floor_records_exact':totalfloor,'requests_with_nonempty_feasible_interval':wins,
            'empty_intervals_encountered_best0_at0_no_actual_witness':zero_at0}

def main():
    p=argparse.ArgumentParser()
    p.add_argument('--cpp',type=Path,required=True)
    p.add_argument('--out',type=Path,default=HERE/'frontier-result.json')
    a=p.parse_args()
    result={'frontier_cpp_sha256':hashlib.sha256(a.cpp.read_bytes()).hexdigest()}
    with tempfile.TemporaryDirectory(prefix='frontier-independent-') as work:
        exe=Path(work)/'frontier'
        subprocess.run(['g++','-O2','-std=c++17',str(a.cpp),'-o',str(exe)],check=True)
        result.update(test(exe))
    a.out.write_text(json.dumps(result,indent=2)+'\n')
    print(json.dumps(result,indent=2))

if __name__=='__main__':
    main()
