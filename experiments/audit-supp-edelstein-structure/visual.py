from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import argparse,csv,hashlib,re
p=argparse.ArgumentParser();p.add_argument("package",type=Path);p.add_argument("raw",type=Path);p.add_argument("--out",type=Path)
a=p.parse_args()
with (a.package/'SOURCES.tsv').open()as f:rows=list(csv.DictReader(f,delimiter="\t"))
for rr in rows:
 id=rr["id"]
 sha=rr["sha256_of_reviewed_original_or_master_derivative"]
 if not re.fullmatch("[a-f0-9]{64}",sha):continue
 raw=a.raw/(id+".jpg")
 hh=hashlib.sha256(raw.read_bytes()).hexdigest()
 if hh!=sha:raise ValueError((id,sha,hh))
 im=Image.open(raw)
 assert im.size==tuple(map(int,rr["raster_px"].split("x"))),(id,im.size)
 im.load()
 x,y,w,h=map(int,rr["xywh_pixels"].split(","))
 print(id,im.size,(x,y,x+w,y+h),hh)
 if a.out:
  view=im.crop((x,y,x+w,y+h))
  view.thumbnail((1150,1050))
  view.save(a.out/(id+"-target.jpg"),quality=94)
  iw,ih=im.size; i=im.copy();i.thumbnail((1100,700))
  sx,sy=i.width/iw,i.height/ih
  d=ImageDraw.Draw(i);d.rectangle((round(x*sx),round(y*sy),round((x+w)*sx),round((y+h)*sy)),outline="#e925c0",width=2)
  i.save(a.out/(id+"-page.jpg"),quality=92)
  if id=="VMS-CAN":
   im.crop((6830,1270,7220,1622)).resize((975,880)).save(a.out/"native-detail.jpg",quality=94)
  if id=="BERN":
   im.crop((4600,2140,5250,2870)).resize((910,1022)).save(a.out/"bern-right-detail.jpg",quality=94)
  if id=="H2":
   im.crop((228,165,646,460)).resize((836,590)).save(a.out/"h2-readback.jpg",quality=96)
