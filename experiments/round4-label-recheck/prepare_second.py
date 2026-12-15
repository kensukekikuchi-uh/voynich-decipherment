#!/usr/bin/env python3
"""External Yale JPEGs and fixed region masks for an exploratory second scoring panel."""
from pathlib import Path
import hashlib,os,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/'round4-label-first'))
from prepare_images import scan,cut,tile,src
src['repeat-left.jpg']=('https://collections.library.yale.edu/iiif/2/1006250/full/930,/0/default.jpg','357b08b35a1f73fa1ced5a390f2da0bde43a41b3b49ab6b31aad72a478052c72')
REGIONS={
 'f99v.6':[(792,66),(956,63),(1065,79),(1063,117),(1090,120),(1119,138),(1050,160),(947,179),(913,179),(882,164),(889,207),(913,211),(940,224),(956,266),(927,322),(869,339),(862,256),(864,236),(879,219),(853,195),(803,181)],
 'f99v.7':[(946,240),(1009,201),(1052,175),(1103,185),(1124,188),(1154,145),(1155,83),(1181,64),(1218,64),(1220,90),(1185,92),(1178,122),(1164,155),(1144,201),(1155,252),(1160,335),(1124,347),(1098,312),(1047,336),(947,305)],
 'f99v.8':[(1170,352),(1174,305),(1203,273),(1215,206),(1236,157),(1249,102),(1291,65),(1316,66),(1279,104),(1265,162),(1279,208),(1293,299),(1304,320),(1262,319),(1242,348),(1225,304),(1218,291)],
 'f101v.10':[(203,365),(228,324),(295,321),(331,349),(328,413),(361,402),(360,445),(343,461),(317,499),(277,502),(246,477),(231,446),(207,493),(198,460)],
 'f101v.11':[(327,352),(351,293),(386,292),(411,324),(445,305),(468,340),(449,355),(474,370),(478,403),(398,403),(422,434),(388,495),(262,499),(283,464),(326,432),(355,410),(363,392)],
 'f101v.12':[(443,452),(455,411),(494,403),(477,351),(500,295),(542,277),(619,310),(631,329),(615,392),(593,376),(577,359),(569,404),(585,437),(567,493),(468,462)]
}
ORDER=sorted(REGIONS,key=lambda i:hashlib.sha256(('fern-second:'+i).encode()).hexdigest())
def main(dest):
 page=Image.new('RGB',(3*334,2*366),'#E0E1DD')
 b=ImageDraw.Draw(page)
 font=ImageFont.truetype('DejaVuSans-Bold.ttf',22)
 for n,i in enumerate(ORDER):
  im=scan('blsrc.jpg' if i.startswith('f99v') else 'repeat-left.jpg')
  a=tile(cut(im,REGIONS[i]),305,292)
  x=(n%3)*334;y=(n//3)*366
  b.rectangle((x+3,y+3,x+330,y+362),fill='#F7F5EC')
  b.text((x+16,y+11),'U'+str(n+1),font=font,fill='#273543')
  page.paste(a,(x+(334-a.width)//2,y+43+(304-a.height)//2))
 out=Path(dest);out.parent.mkdir(exist_ok=True,parents=True);page.save(out)
 print(hashlib.sha256(out.read_bytes()).hexdigest())
if __name__=='__main__':main(sys.argv[1])
