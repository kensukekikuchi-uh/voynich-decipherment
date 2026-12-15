#!/usr/bin/env python3
"""Diagnostic of why the same 940 nm transmission preview fails the existing gate."""
import hashlib,json,sys
from pathlib import Path
import numpy as np
if len(sys.argv)!=4:
 raise SystemExit('verify_preview.py frozen-pack Y70.jpg A70-TX.jpg')
pack,yale,preview=map(Path,sys.argv[1:])
sys.path.insert(0,str(pack))
import registration as a
assert hashlib.sha256(yale.read_bytes()).hexdigest()=='c8f24b6be5451aba49eb793784c43cb7fc8341dca8a58ff43fc1eebf4877b60c'
assert hashlib.sha256(preview.read_bytes()).hexdigest()=='6d24fa25f3258a76cbd7b1e56e6b7ebc3f0da00766d343aa0cf0d79cccfcb52b'
x,sx,w=a.from_image(yale);y,sy,h=a.from_image(preview)
c=a.CFG['70'];u=np.array([[0.,0.],[h[0]/w[0],0.],[0.,h[1]/w[1]]])
z,p=a.phase(c,x,sx,y,sy,u)
r=a.findpts(c,x,sx,y,sy,z,d=36)
try:
 a.train(r,z,12)
except ValueError as e:
 assert str(e)=='not enough uniquely correlated train patches'
else:
 raise AssertionError('preview passed; expected frozen early failure')
v={'coarse_ncc':p[0],'all_patches':len(r),'outer_fit_candidates_total':sum(not w[-2]for w in r),
   'passing_train_labels':sum(w[-1] and not w[-2]for w in r),'passing_held_labels':sum(w[-1] and w[-2]for w in r),
   'require_min_for_affine':6,'frozen_attempt_exit':1,'transmission_940_used_as_target_vote':False}
print(json.dumps(v,indent=2))
