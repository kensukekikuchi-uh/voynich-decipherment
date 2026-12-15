#!/usr/bin/env python3
"""Independent residual and positive-control audit, neither reads new glyphs nor rewrites old evidence."""
import argparse,csv,hashlib,json,math
from pathlib import Path
import numpy as np
from PIL import Image,ImageOps
from scipy.ndimage import gaussian_filter

MANIFEST = '3153894ab568252d380a8b34cbfd9ed6c40007c06ff6a3233fbffabb4b7197e6'
CASES = {
 'reg70-flu.json': ('Y70.jpg','R70-FLU.jpg', (1644,1670,260), False),
 'reg70-flb.json': ('Y70.jpg','R70-FLB.jpg', (1644,1670,260), False),
 'reg70-ir.json': ('Y70.jpg','A70-IR.jpg', (1644,1670,260), True),
 'reg71-uv.json': ('Y71.jpg','A71-UV.jpg', (1280,1770,299), True),
 'reg71-cmp.json':('Y71.jpg','A71-CMP.jpg',(1280,1770,299), True)}
TRU = {
 'Y71V.jpg':'yale-71v.jpg','A70-TX.jpg':'atlas70-tx.jpg','D-F1-side.png':'davis-f1r-side.png',
 'D-Mirror.png':'davis-mirror-exhibit.png','D-R14-crop.jpg':'davis-70bl.jpg',
 'A01-FL.jpg':'atlas1-fl.jpg','A01-UV.jpg':'atlas1-uv.jpg'}
TARGET = {'70': (1610,1726,1826,1840), '71': (1180,1842,1381,1963)}

def digest(p):
 with p.open('rb') as f:return hashlib.file_digest(f,'sha256').hexdigest()
def loadj(p):return json.loads(p.read_text())
def square_cross(x,y,u,v,k):
 return abs(x-u)<k and abs(y-v)<k
def inphase(x,y,phase):
 cx,cy,r=phase
 return abs(x-cx)<=3*r and abs(y-cy)<=3*r and math.hypot(x-cx,y-cy)>1.12*r

def checks(reg, seed, with_phase):
 names=np.array(reg['fit_rows_schema'])
 ix={x:i for i,x in enumerate(names)}
 chosen={tuple(k)for k in reg['phase2_inlier_keys']}
 rr=np.array(reg['phase2_all'])
 X=np.c_[np.ones(len(rr)),rr[:,[ix['x'],ix['y']]]]
 Y=rr[:,[ix['ms_x'],ix['ms_y']]]
 a=np.array(reg['final_affine'])
 k=np.array([tuple(t)in chosen for t in rr[:,:2]])
 held=rr[:,ix['held_out']].astype(bool); quality=rr[:,ix['quality']].astype(bool)
 good_held=held & quality
 assert not np.any(k & held)
 # Independent QR fit of the kept row correspondences, without importing registration.py.
 q,r=np.linalg.qr(X[k,:])
 est=np.linalg.solve(r,q.T@Y[k,:])
 assert np.max(abs(est-a))<1e-8 
 m=np.linalg.inv(a[1:,:])
 dist=np.linalg.norm((X@est-Y)@m,axis=1)
 assert np.max(abs(dist-rr[:,ix['err_yale_px']]))<1e-8
 assert len(dist[good_held]) and np.allclose(dist[good_held],reg['yale_held_errors'],atol=1e-8)
 assert len(dist[k]) and np.allclose(dist[k],reg['yale_train_errors'],atol=1e-8)
 off=TARGET[reg['folio']]
 x0,y0,x1,y1=off
 def supporting_overlap(this, edge=52):
  x,y=this[2:4]
  return max(x-edge,x0)<min(x+edge,x1) and max(y-edge,y0)<min(y+edge,y1)
 hrows=rr[good_held];trows=rr[k]
 bounds=np.array([[1,x,y] for x in (x0,x1,(x0+x1)/2)for y in (y0,y1,(y0+y1)/2)])
 leave=[]
 for ring in sorted({int(row[0]) for row in trows}):
  keep=k & (rr[:,0]!=ring)
  n=int(sum(keep))
  t,z=np.linalg.qr(X[keep,:])
  b=np.linalg.solve(z,t.T@Y[keep,:])
  leave.append(dict(omitted_ring=ring,n_still_fit=n,shift_max_Yale_px=float(max(np.linalg.norm(bounds@(b-a)@m,axis=1))),
      hold_max_using_new_fit_Yale_px=float(max(np.linalg.norm((X[good_held]@b-Y[good_held])@m,axis=1)))))
 return dict(train=len(trows),held=int(sum(held)),held_good=len(hrows),rejected_all=int(sum(~quality)),
    held_median=float(np.median(dist[good_held])),held_max=float(max(dist[good_held])),
    target_native_yale=off,target_local_MSI_column_scales=[float(np.linalg.norm(a[1,:])),float(np.linalg.norm(a[2,:]))],
    target_and_fine_train_patch_overlap=sum(supporting_overlap(v)for v in trows),
    target_and_fine_train_max_support_overlap=sum(supporting_overlap(v,76)for v in trows),
    target_and_held_patch_overlap=sum(supporting_overlap(v)for v in hrows),
    accepted_held_centers_within_coarse_phase_mask=sum(inphase(*v[2:4],seed)for v in hrows)if with_phase else None,
    independent_initialization_not_implied=with_phase,
    held_104_square_overlaps_at_least_one_train=sum(any(square_cross(*v[2:4],*w[2:4],104)for w in trows)for v in hrows),
    held_152_square_overlaps_at_least_one_train=sum(any(square_cross(*v[2:4],*w[2:4],152)for w in trows)for v in hrows),
    selected_held_keys=[list(map(int,v[:2]))for v in hrows],
    target_shift_frozen_correspondences_only_leave_a_ring=leave)
def load_rgb(p):
 return ImageOps.exif_transpose(Image.open(p)).convert('RGB')
def warp(img,bbox,mirror=False):
 w,h=432,128
 x,y,xx,yy=bbox
 # Decoder native image with 16-pixel margin, matching the specified physical inputs.
 sx=(xx-x)/w;sy=(yy-y)/h
 return np.asarray(img.transform((w+32,h+32),Image.Transform.AFFINE,
    (-sx if mirror else sx,0,xx+16*sx if mirror else x-16*sx,0,sy,y-16*sy),
    Image.Resampling.BICUBIC),dtype=np.float32)
def field(img,kind):
 v=np.transpose(img,(2,0,1))
 scalar = {'dark_luma':v.T@np.array([-.25,-.55,-.2],np.float32),'dark_G':-v[1].T,'blue_minus_red':(v[2]-v[0]).T}[kind].T
 return gaussian_filter(scalar,1.2)-gaussian_filter(scalar,6.0)
def pcoef(a,b):
 return float(np.corrcoef(a.ravel(),b.ravel())[0,1])
def scores_with_gap(a,b,baseline):
 # Post hoc sensitivity: 90-px reference gap, exceeding 2*24px filter support + 28px offset search diameter.
 i,j,k,l=(10,311,316,416) if baseline else (10,240,330,416)
 y=26;yy=128;x=16+i;xx=16+j;h=16+k;hh=16+l
 tr=a[y:yy,x:xx]
 best=max((pcoef(tr,b[y+dy:yy+dy,x+dx:xx+dx]),dx,dy)
                 for dy in range(-14,15)for dx in range(-14,15))
 n,dx,dy=best
 return [n,dx,dy,pcoef(a[y:yy,h:hh],b[y+dy:yy+dy,h+dx:hh+dx])]
def ghost_audit(d,ipt):
 control=loadj(d/'ghost.json')
 r0=tuple(control['recto']['bbox']);r1=tuple(control['verso_mirror']['bbox'])
 recto=load_rgb(ipt/'Y70R.jpg');fl=load_rgb(ipt/'R70-FLB.jpg')
 a=field(warp(recto,r0),'dark_luma')
 w=r1[2]-r1[0];h=r1[3]-r1[1]
 orig=loadj(d/'ghostmatch-flb.json')
 z={}
 for orient,dx,dy,flip in [('mirror',0,0,True),('nonmirror',0,0,False),('mirror-left',-w,0,True),
                         ('mirror-right',w,0,True),('mirror-up',0,-h,True),('mirror-down',0,h,True)]:
  b=warp(fl,tuple(t+(dx if i%2==0 else dy)for i,t in enumerate(r1)),flip)
  z[orient]={}
  for kind,oldtr,oldx,oldy,oldho in orig[orient]:
   v=field(b,kind)
   n,x,y,r=scores_with_gap(a,v,True)
   assert (x,y)==(oldx,oldy) and abs(r-oldho)<1e-6 and abs(n-oldtr)<1e-6, (orient,kind)
   z[orient][kind]={'same_rule':[n,x,y,r], 'posthoc_disjoint_bands':scores_with_gap(a,v,False)}
 # Pixel-identical control only verifies code path, never an assay for weak tracing through the parchment.
 same=scores_with_gap(a,a,False)
 assert abs(same[-1]-1)<1e-9 and same[1:3]==[0,0]
 return dict(known_positive=control,details=z,simulated_exact_duplicate=same)
def main():
 p=argparse.ArgumentParser();p.add_argument('pack',type=Path);p.add_argument('core_inputs',type=Path)
 p.add_argument('optional',type=Path)
 arg=p.parse_args(); d=arg.pack; inp=arg.core_inputs; cache=arg.optional
 assert digest(d/'SHA256SUMS')==MANIFEST
 for row in (d/'SHA256SUMS').read_text().splitlines():
  h,n=row.split(maxsplit=1);assert digest(d/n.strip())==h
 sources={t['name']:t for t in csv.DictReader((d/'SOURCES.tsv').open(),delimiter='\t')}
 observed={}
 for n,v in sources.items():
  f=inp/n if (inp/n).exists()else cache/TRU.get(n,n)
  if f.exists():
   assert v['sha256']==digest(f),f
   with Image.open(f) as im:
    observed[n]={'encoded_size':im.size,'display_size':ImageOps.exif_transpose(im).size,'orientation':im.getexif().get(274,None)}
  else:
   observed[n]={'state':'not in this audit input; not counted as scored'}
 for n,v in (('PL','PLAN.md'),('Ct','CONTROL_LOCK.md')):
  assert len((d/v).read_bytes())>100
 a={}
 for name,(base,MS,seed,ph) in CASES.items():
  z=loadj(d/name)
  assert digest(inp/base)==z['yale_sha'] and digest(inp/MS)==z['ms_sha']
  assert observed[base]['display_size']==tuple(z['yale_xy']) and observed[MS]['display_size']==tuple(z['ms_xyp'])
  a[name]=checks(z,seed,ph)
 ghost=ghost_audit(d,inp)
 print(json.dumps(dict(inputs=observed, registrations=a, ghost=ghost),sort_keys=True,indent=2,default=lambda x:x.item()))
if __name__=='__main__':main()
