#!/usr/bin/env python3
"""Neutral registered photodetails; no weighting or lexical transform."""
from pathlib import Path
import argparse,json
from PIL import Image,ImageOps,ImageDraw
import numpy as np
from registration import CFG

def load(p):
 return ImageOps.exif_transpose(Image.open(p)).convert('RGB')
def crop(im, box, co):
 if co is None:return im.crop(box)
 p,q,r,s=box;m=np.array(co)
 const=np.array([1,p,q])@m
 return im.transform((r-p,s-q),Image.Transform.AFFINE,
    tuple((m[1,0],m[2,0],const[0],m[1,1],m[2,1],const[1])),Image.Resampling.BICUBIC)
def create(layout, ims, matrices):
 cells=[[crop(im,box,c) for im,c in zip(ims,matrices)] for _,box in layout]
 col=max(p[0].width for p in cells)+16
 board=Image.new('RGB',(col*len(ims)+12,sum(p[0].height+22 for p in cells)+12),'white');d=ImageDraw.Draw(board);y=6
 for (name,box),variants in zip(layout,cells):
  d.text((7,y),str(name),fill='black')
  for i,variant in enumerate(variants):board.paste(variant,(i*col+8,y+15))
  y+=variants[0].height+22
 return board
def main():
 p=argparse.ArgumentParser()
 p.add_argument('folio',choices=CFG);p.add_argument('yale',type=Path)
 p.add_argument('out',type=Path);p.add_argument('ms_reg',nargs='+',help='MSI jpg::registration JSON')
 a=p.parse_args()
 ims=[load(a.yale)];mat=[None]
 for pair in a.ms_reg:
  im,reg=pair.split('::')
  ims.append(load(im));mat.append(json.load(open(reg))['final_affine'])
 c=CFG[a.folio]
 # independent appearance/ink controls interleaved; returned col order always Yale, first MSI, second MSI.
 layout=[('01',c['controls']['B1']),('02',c['target']),('03',c['controls']['B2']),('04',c['controls']['V'])]
 create(layout,ims,mat).save(a.out)
if __name__=='__main__': main()
