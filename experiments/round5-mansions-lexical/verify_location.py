"""Confirm cyclic order with Yale sheet, IVTFF hour tags and mask locations.
Ryan Allen, glyph map 2026-11-22 CC BY 4.0, https://ryanallen.com/voynich/
The seven unlocalized rays are proposed by interpolation for image inspection, not claimed ink masks.
"""
import numpy as np,zipfile,csv,re,json,os,io,math,pathlib
from PIL import Image,ImageDraw
from scipy.ndimage import map_coordinates
from acquire import files,get,cache,sha
D=pathlib.Path(os.environ.get('VM_INK',cache))
def checked(src,url,digest):
 p=D/src
 if p.exists():assert digest==sha(p.read_bytes());return p
 return get(p.name,url,digest,True)
def main():
 gp=checked('glyph.zip','https://ryanallen.com/voynich/glyph-map/glyph-map.zip','d0b9bf0b7b12f2a62848a83b0c0127555a6d0f0e4b20728249f2d51c1908b02e')
 img=checked('raw/f69v+f70r.jpg','https://collections.library.yale.edu/iiif/2/1006199/full/full/0/default.jpg','709419c3c6861c216b1746261884e08a38f1b5a2b052ad129e78cdd73697b5e9')
 cache.mkdir(exist_ok=True,parents=True)
 z=files()['ZL'].read_bytes().decode('latin-1')
 tags=re.findall(r'^<f69v\.(\d+),@Ri>\s*<!(\d\d):(\d\d)>',z,re.M)
 assert [int(r[0]) for r in tags]==list(range(4,32))
 tagtheta=np.unwrap(np.radians([(int(h)*30+int(m)/2-90)%360 for n,h,m in tags]))
 assert np.all(np.diff(tagtheta)>0) and tagtheta[-1]-tagtheta[0]<math.tau
 g={}
 with zipfile.ZipFile(gp) as w:
  for rec in csv.DictReader(io.StringIO(w.read("glyph-map/words.tsv").decode()),delimiter='\t'):
   if rec["page"]=="f69v" and int(rec['locus'].split('.')[1])>=4:
    g.setdefault(int(rec['locus'].split('.')[1]),[]).append([int(rec['ink_'+a]) for a in ['x0','y0','x1','y1']])
 assert len(g)==21
 centers=np.array([np.vstack((np.array(g[k])[:,:2],np.array(g[k])[:,2:])).mean(axis=0) for k in sorted(g)])
 center=np.linalg.lstsq(np.c_[2*centers,np.ones(len(centers))],(centers*centers).sum(axis=1),rcond=None)[0][:2]
 theta=np.unwrap(np.arctan2(*((centers-center)[:,::-1].T)))
 assert np.all(np.diff(theta)>0) and theta[-1]-theta[0]<math.tau
 full=np.interp(np.arange(4,32),sorted(g),theta)
 widths=np.diff(np.r_[full,full[0]+math.tau])*180/math.pi
 theta2=np.radians(np.array([float(v) for v in os.environ.get('EXTRA','').split()]))
 if theta2.size:
  assert len(theta2)==len(full)
  full=theta2
 rows=[{'n':k,'angular_tag':f'{tags[k-4][1]}:{tags[k-4][2]}','map_words':len(g.get(k,[])),'degree_if_known':round(math.degrees(full[k-4]),2) if k in g else None,'view_axis_degrees':round(math.degrees(full[k-4]),2)} for k in range(4,32)]
 source=np.asarray(Image.open(img).crop((0,0,3020,3100)).convert('RGB'))
 h,w=156,505
 o=Image.new('RGB',((w+36)*4,h*7),'#f9fafb')
 dr=ImageDraw.Draw(o)
 for idx,a in enumerate(full):
  rad=np.linspace(812,333,w)
  vert=np.linspace(-78,78,h)[:,None]
  x,y=center
  u=x+rad*np.cos(a)+vert*np.sin(a)
  v=y+rad*np.sin(a)-vert*np.cos(a)
  cell=np.dstack([map_coordinates(source[...,j],[v,u],order=1) for j in range(3)])
  dx=(idx//7)*(w+36);dy=(idx%7)*h
  o.paste(Image.fromarray(cell),(dx+36,dy))
  dr.text((dx+3,dy+65),str(idx+4)+('?' if idx+4 not in g else ''),fill='#162030')
 o.save(cache/'vms_order.png')
 result=dict(center_approx=[round(a,3) for a in center],n_annotated=len(g),unplaced=sorted(set(range(4,32))-set(g)),notes='Screen y increases down; 0° faces right, clockwise increasing. Per-slot picture split is inspection only.',rows=rows)
 path=pathlib.Path("location.json")
 if not theta2.size:
  s=json.dumps(result,indent=1)+'\n'
  if path.exists():assert path.read_text()==s
  else:path.write_text(s)
 print(result['center_approx'],result['unplaced'])
if __name__=='__main__':main()
