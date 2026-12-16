"""Compare independent meet-in-the-middle implementation in peer.py to the exact DP."""
import json,hashlib,subprocess,sys
from pathlib import Path
assert hashlib.sha256(Path("peer.py").read_bytes()).hexdigest()=="c262865596e0c1327d21e2f168af5ed42152da46475967ec624d06f69ccc80a0"
expected=json.loads(Path("permutations.json").read_bytes())["rows"]
independent=[json.loads(x)for x in subprocess.check_output([sys.executable,"-B","peer.py","neutral.json"],text=True).splitlines()]
assert len(independent)==len(expected)==3
for row,b,k in zip(expected,independent,[100511168,7917280,61792]):
 assert k==row["hit_both_incorrect"]["count"]
 a=row["rare"]
 assert b['n_allocations']==a['total']==row['hit_both']['count']==row['hit_full_folio']['count']
 assert b['at_least']==a['at_least']and b['above']==a['strict_above']and b['tied']==a['equal']
 for key in ('maximum','observed'):assert abs(float(a[key])-b[key])<1.e-10
 print(a["total"],k,b["at_least"],b["tied"],'OK')
