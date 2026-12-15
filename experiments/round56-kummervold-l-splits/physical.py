#!/usr/bin/env python3
"""Rebuild eight fixed Yale windows and anonymized reader sheet; no network."""
import csv
import hashlib
import json
import random
import sys
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont

P=Path(__file__).resolve().parent

def sha(p):
    return hashlib.sha256(p.read_bytes()).hexdigest()

def manifest(cache):
    x=json.loads((P/"results.json").read_text())
    ob=[]
    for g,j in x["fixed_image_selection"].items():
        for a in j:
            f,l=a["face"],a["line"]
            q=json.loads((cache/"geometry"/(f+".json")).read_text())
            assert q["release"]=="1.3.1",f
            line=[w for w in q["words"] if w[0].startswith(f"{f}.{l}.")]
            found=[]
            for i,w in enumerate(line):
                if 0<i<len(line)-1 and a["unit"] in w[3:6] and a["left"] in line[i-1][3:6] and a["right"] in line[i+1][3:6]:
                    found.append((line[i-1],w,line[i+1]))
            assert len(found)==1,(g,f,l)
            prev,word,nxt=found[0]
            boxes=[h[2] for h in found[0]]
            x0=max(0,min(k[0] for k in boxes)-14)
            y0=max(0,min(k[1] for k in boxes)-12)
            x1=min(q["width"],max(k[2] for k in boxes)+14)
            y1=min(q["height"],max(k[3] for k in boxes)+12)
            ob.append({"test":a,"kind":g,"canvas":q["canvas"],"target_map_id":word[0],
                 "context_boxes_xyxy":boxes,"yale_rect_xywh":[x0,y0,x1-x0,y1-y0],
                 "geometry_url":f"https://simoneresearch.com/research/voynich/explorer/data/v1/folio/{f}.json",
                 "photo_url":q["service"]+f"/{x0},{y0},{x1-x0},{y1-y0}/full/0/default.jpg"})
    random.Random(736152).shuffle(ob)
    return {f"{j:02d}":o for j,o in enumerate(ob,1)}

def build_sheet(cache, m, output):
    sheet=Image.new("RGB",(1280,746),(240,240,240))
    d=ImageDraw.Draw(sheet)
    fnt=ImageFont.load_default(size=18)
    for key,o in m.items():
        f=o["test"]["face"]
        p=cache/"photo"/(f+".jpg")
        i=Image.open(p).convert("RGB")
        x0,y0,w,h=o["yale_rect_xywh"]
        assert i.size==(w,h),(key,i.size,(w,h))
        scale=min(1.32,612/i.width,147/i.height)
        small=i.resize((round(i.width*scale),round(i.height*scale)),Image.Resampling.LANCZOS)
        j=int(key)-1; tilex=j%2*640; tiley=j//2*185
        d.text((tilex+10,tiley+7),key,fill=(32,32,32),font=fnt)
        sx=tilex+(640-small.width)//2; sy=tiley+30
        sheet.paste(small,(sx,sy))
        a,b,c,e=o["context_boxes_xyxy"][1]
        # Bracket shows only target extent from public word-box index, not a putative cut.
        v=sx+(a-x0)*scale
        z=sx+(c-x0)*scale
        k=sy-4
        d.line([(v,k+2),(v,k),(z,k),(z,k+2)],fill=(62,87,107),width=2)
    assert not output.exists()
    sheet.save(output)
    return sha(output)

def verify(cache,m):
    with (P/"PHYSICAL-SHA.tsv").open() as f:
        tags={(line["directory"],line["filename"]):line["sha256"]
              for line in csv.DictReader(f,delimiter="\t")}
    assert len(tags)==2*len(m)
    for a,h in tags.items():
        assert sha(cache/a[0]/a[1])==h
    assert m==json.loads((P/"PHYSICAL-SELECTOR.json").read_text())
    if len(sys.argv)>3:
        print(build_sheet(cache,m,Path(sys.argv[3])))
    print("verified",len(m),"exact source positions and mirrors")

if __name__=="__main__":
    cache=Path(sys.argv[1])
    data=manifest(cache)
    if sys.argv[2]=="plan":
        print(json.dumps(data,ensure_ascii=False,indent=2,sort_keys=True))
    elif sys.argv[2]=="verify":
        verify(cache,data)
