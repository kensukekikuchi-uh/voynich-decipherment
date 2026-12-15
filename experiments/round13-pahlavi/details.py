"""Produce one row for every image, not just selected agreements; only Yale pixels in evidence.png."""
from inspect_pieces import *
import csv
from PIL import ImageFont
from math import atan2,pi
H=Path(__file__).resolve().parent
get=lambda f:json.loads((H/f).read_text())
E=get('evidence.json');pos=get('localization.json');a=get('score.json')['conditions'];T=get('targets.json')
S=get('yale.json')
fig=Image.new('RGB',(1220,650),'#faf9f6');dr=ImageDraw.Draw(fig)
font=lambda n:ImageFont.load_default(size=n)
dr.text((42,22),'MS 408   /   Appendix A: fixed readings vs. the photographs',font=font(31),fill='#142d3d')
dr.text((42,70),'Yale images, rotated to face the reader; labels refer to the printed proposal, not a translation.',font=font(20),fill='#354e60')
slides={'X11':(0,0,'Pisces  /  mahig','EVA: oteey'),'X05':(1,0,'Libra month  /  day','EVA: oteey'),'X15':(0,1,'Printed as Gemini; located on Virgo','EVA: sheokey.okealy.[cut]'),'X04':(1,1,'Aries II  /  wahig ? (excluded)','EVA: oteey')}
with open(H/'rows.csv','w',encoding='utf-8-sig',newline='') as f:
 wr=csv.writer(f)
 wr.writerow('id class order target nominal real_locus center_x center_y clock clockwise_deg ncc ZL IT complete_distance consonants_distance best_id noedit_single_localized note official_url'.split())
 for k,(p,z,t,note) in E.items():
  spot=C[k]['rowcol'];r=int(spot[:-1])-1;kind=spot[-1];x=T[r][0];l=p.split('.')[0]
  ref=max((v for j,n,v in pos if j==k and n==l),key=lambda v:v[0])
  rho,ix,iy,th,sc=ref;g=G[l];r2=g['rim']+(335 if l=='f70v1' else 144)
  cx,cy=[round(gc+a-r2)for gc,a in zip(g['center'],(ix,iy))]
  hh=round(((atan2(iy-r2,ix-r2)/2/pi+.25)%1)*720)%720;clock='%02d:%02d'%(hh//60 or 12,hh%60)
  a0=a['ZL_'+kind];ks=a0['ordered_ids']
  url=S[str(g['scan'])+'.jpg']['url']
  scores=['NA']*4
  if k in ks:
   j=ks.index(k);m=a0['consonant']
   scores=[a0['full']['matrix'][j][j],m['matrix'][j][j],' '.join(ks[ix]for ix in m['winners'][j]),k in m['eligible']]
  wr.writerow([k,kind,r+1,T[r][1 if kind=='A' else 2],x,p,cx,cy,clock,th,rho,z,t or z,*scores,note,url])
  if k in slides:
   col,row,name,word=slides[k]
   sx=43+590*col;sy=121+255*row
   dr.text((sx,sy),k+'    '+name,font=font(22),fill='#173646')
   dr.text((sx,sy+34),p+'   |    '+clock+'     '+word,font=font(18),fill='#345465')
   pic=view(k,l,ref)
   scale=min(535/pic.width,166/pic.height)
   pic=pic.resize((round(pic.width*scale),round(pic.height*scale)),Image.Resampling.BICUBIC)
   fig.paste(pic,(sx+(534-pic.width)//2,sy+67+(164-pic.height)//2))
fig.save(H/'evidence.png')

