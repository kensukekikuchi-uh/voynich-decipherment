#!/usr/bin/env python3
"""Reproduce non-scoring edge continuations and known show-through illustration."""
from pathlib import Path
from PIL import Image,ImageOps,ImageDraw
import json,sys
import plate
I=Path(sys.argv[1]); D=Path(sys.argv[2])
cases={
 '70': (['Y70.jpg','R70-FLU.jpg','R70-FLB.jpg','A70-IR.jpg'],['reg70-flu.json','reg70-flb.json','reg70-ir.json'],(1638,1809,1812,1921)),
 '71': (['Y71.jpg','A71-UV.jpg','A71-CMP.jpg'],['reg71-uv.json','reg71-cmp.json'],(1208,1914,1393,2018))}
for name,(inputs,regs,box) in cases.items():
 vs=[plate.load(I/n) for n in inputs]
 aff=[None]+[json.load((D/n).open())['final_affine'] for n in regs]
 plate.create([('lower-border continuation only',box)],vs,aff).save(D/f'lower-{name}.png')
 if name=='70':plate.create([('fixed target incl existing note',plate.CFG[name]['target'])],vs,aff).save(D/'target70-ir.png')
gs=json.load((D/'ghost.json').open())
a=Image.open(I/'Y70R.jpg').crop(tuple(gs['recto']['bbox']))
b=ImageOps.mirror(ImageOps.exif_transpose(Image.open(I/'R70-FLB.jpg')).crop(tuple(gs['verso_mirror']['bbox'])))
out=Image.new('RGB',(420,300),'white')
dr=ImageDraw.Draw(out)
for n,q in enumerate((a,b)):
 dr.text((4,150*n),('Opposite side e.g. recto','Verso in horizontal reflection')[n],fill='black')
 out.paste(q.resize((410,127),Image.Resampling.LANCZOS),(4,n*150+15))
out.save(D/'mirror-relocalized.png')
