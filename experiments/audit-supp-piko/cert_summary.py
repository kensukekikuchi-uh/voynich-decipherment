#!/usr/bin/env python3
"""Run the alternate verifier and check the exact integer partition."""
from hashlib import sha256
from math import factorial
import subprocess
import json
import sys
from pathlib import Path

binary, work, old = map(Path,sys.argv[1:4])
expected = json.loads((old/'optima.json').read_text())['cases']
covered = factorial(22)
out = {}
for tag,cap,expected_ties in (('allraw',12,362880),('allrev',11,3643920),
                              ('cleanraw',10,1577520),('cleanrev',10,862560)):
    f = work/('fresh-'+tag+'.txt')
    data = f.read_bytes()
    results = subprocess.run([str(binary),str(cap)],input=data,check=True,capture_output=True)
    lines = [list(map(int,x.split())) for x in results.stdout.decode().splitlines()]
    assert [x[0] for x in lines] == list(range(23))
    nodes = sum(e for _,e,_,_ in lines)
    tied = sum(factorial(n)*a for n,_,_,a in lines)
    below = sum(factorial(n)*b for n,_,b,_ in lines)
    assert tied == expected_ties and below+tied == covered
    out[tag] = dict(best=cap,tied=tied,below=below,populated_nodes=nodes,partition=lines,
                    fresh_candidate_sha=sha256(data).hexdigest())
    print(tag,cap,tied,nodes)
(work/'INDEPENDENT-CERTIFICATE.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
