#!/usr/bin/env python3
from prepare_second import ORDER
from score import BLIND,tab
from pathlib import Path
import argparse,json,hashlib
# Same field codes as ../round4-label-first/score.py
# New: L leaf-only; '0' for no root; H arrow/heart notch; N in last slot = absent/straight.
U=['BF?NF','RF0NC','L0HN?','RM0NN','?S?NC','BFHNN']
def main():
 p=argparse.ArgumentParser();p.add_argument('--write',action='store_true')
 args=p.parse_args();code=dict(zip(ORDER,U))
 target1=code['f99v.6'];target2=code['f101v.10']
 out=dict(locked={'PLAN.md':'8021723efa9ea6fb0c47dd945ad06aab24ee0015da3217aa46b79d88ccfb0562',
                  'LOCATIONS.md':'77ef9e221b708e52dbe2cdf775053b84fceb79d15a6cc7a9a3c2410d86773c01'},
          checkshash='d5376ef4205fb318ef8693ae666efd5c4ba0580fe8ec21e96fdb9e13131e1802',
          key=ORDER,observations=code,otaly=tab(target1,BLIND,'F'),okol_ambiguous_C=tab(target2,BLIND,'C'),
          okol_ambiguous_I=tab(target2,BLIND,'I'))
 assert all(hashlib.sha256(Path(k).read_bytes()).hexdigest()==h for k,h in out['locked'].items())
 for k in ['otaly','okol_ambiguous_C','okol_ambiguous_I']:
  v=out[k]
  print(k,{a:b for a,b in v.items() if a!='rows'},'higher',sum(r['total']>v['target_score'] for r in v['rows'].values()),'equal',sum(r['total']==v['target_score'] for r in v['rows'].values()))
 print(ORDER,code)
 f=Path('scores.json')
 if args.write:f.write_text(json.dumps(out,indent=1,sort_keys=True)+'\n')
 else:assert json.loads(f.read_text())==out
if __name__=='__main__':main()
