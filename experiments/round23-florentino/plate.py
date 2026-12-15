"""Visual packet: all 8 f89v1 label loci + 8 same-panel word controls."""
import os,hashlib,random,json,sys
from pathlib import Path
from PIL import Image,ImageDraw
H='6aaa777945f288a8ba206921709292eaaf4ea972f9a0bb59cdf3040aaed3e15a'
boxes={
 '.1':[1023,376,1266,514],'.2':[1357,614,1602,764],'.3':[1880,620,2130,775],'.4':[2771,641,2971,784],
 '.21':[774,2790,1095,2926],'.22':[1358,2728,1676,2896],'.23':[1865,2693,2187,2883],'.24':[2644,2700,2937,2886],
 '.5.w4':[1560,1172,1757,1305],'.5.w6':[1965,1208,2136,1296],'.5.w7':[2138,1173,2306,1300],'.6.w3':[1334,1280,1540,1387],
 '.7.w1':[1060,1332,1241,1437],'.16.w4':[1807,1972,2033,2054],'.18.w6':[2176,2110,2350,2203],'.19.w5':[1654,2150,1900,2246]}
rows=list(boxes);random.Random(20519275).shuffle(rows)
def run(p):
 assert hashlib.sha256(p.read_bytes()).hexdigest()==H
 source=Image.open(p);im=Image.new('RGB',(4*344,4*208),'white')
 data={}
 for j,k in enumerate(rows):
  ix=j%4*344;iy=j//4*208
  r=source.crop(boxes[k])
  xx=ix+(344-r.width)//2;yy=iy+22+(184-r.height)//2
  im.paste(r,(xx,yy))
  ImageDraw.Draw(im).text((ix+5,iy+5),'%02d'%(j+1),fill='black')
  data['%02d'%(j+1)]=dict(locus='f89v1'+k,box=boxes[k])
 im.save('anonymous.png')
 print(json.dumps(data,indent=1))
if __name__=='__main__':run(Path(sys.argv[1]))
