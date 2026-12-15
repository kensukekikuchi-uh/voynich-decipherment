import json, math
from pathlib import Path
import numpy as np
P=Path(__file__).resolve().parent
m={k:json.loads(s) for k,s in (j.split(' ',1) for j in (P/'bleed_results.jsonl').read_text().splitlines())}
def scale(xy,review,native): return np.array(xy)*np.array(native)/np.array(review)
def pred(A,p): return np.array(A)@np.array([1,*p])
C=m['chantilly'];F=m['f57'];A=np.array(F['affine_XY']); S=(603,750);R=(567,750)
c1=np.array([376.3,310.3]);c2=pred(C['affine_XY'],c1)
leaves={}
leaves['Chantilly_f11_v_to_r']={'review_v':c1.tolist(),'review_r':c2.tolist(),
  'native_v':scale(c1,[1000,750],[7216,5412]).tolist(),'native_r':scale(c2,[1000,750],[7216,5412]).tolist(),
  'landmark_count':C['pass_affine'],'landmark_max_leave_one_out_preview_px':max(C['leave_one_out_preview_px']),
  'landmark_max_leave_one_out_native_px':max(C['leave_one_out_preview_px'])*7.216}
for k,p in [('flower_dot',[1741,1443]),('fitted_wide_ring_center',[1731,1457])]:
 v=scale(p,[3028,3769],S)
 r=np.linalg.solve(A[:,1:],v-A[:,0])
 leaves['f57v_'+k]={'review_v':v.tolist(),'review_r':r.tolist(),'native_v':p,'native_r':scale(r,R,[2823,3733]).tolist(),
  'landmark_count':F['pass_affine'],'landmark_max_leave_one_out_preview_px':max(F['leave_one_out_preview_px']),
  'landmark_max_leave_one_out_native_px':max(F['leave_one_out_preview_px'])*max(2823/567,3733/750)}
f70r=np.array([4062,1722])*np.array([1100/8886,480/3876])
x,y=f70r
def rough(a,b,d,e):return e-(x-a)/(b-a)*(e-d)
def vertical(a,b,d,e):return d+(y-a)/(b-a)*(e-d)
rv=np.array([rough(377,655,84,578),vertical(17,459,16,738)])
vx=[rough(377+sa,655+sb,84+sd,578+se) for sa in [-5,5] for sb in [-10,10] for sd in [-18,18] for se in [-4,4]]
vy=[vertical(17+sa,459+sb,16+sd,738+se) for sa in [-2,2] for sb in [-4,4] for sd in [-4,4] for se in [-7,7]]
leaves['f70r1_rough']={'review_r':f70r.tolist(),'review_v':rv.tolist(),'native_r':[4062,1722],'native_v':scale(rv,[604,750],[2979,3700]).tolist(),
 'rough_projection_review_bounds_v_xy':[min(vx),min(vy),max(vx),max(vy)],
 'rough_projection_native_bounds_v_xy':[*scale([min(vx),min(vy)],[604,750],[2979,3700]),*scale([max(vx),max(vy)],[604,750],[2979,3700])],
 'confirmed_local_matched_landmark_count':0}
print(json.dumps(leaves,indent=2))
