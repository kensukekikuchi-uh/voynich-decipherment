from PIL import Image, ImageDraw, ImageFont
import hashlib, random, json
def paired(stem,n):
 a=Image.open(f'{stem}-{n:03}.png').convert('RGB')
 m=Image.open(f'{stem}-{n+1:03}.png').convert('L')
 return Image.composite(a,Image.new('RGB',a.size,'white'),m)
f2=paired('diag',0)
f14=paired('libra',2)
f15=paired('libra',4)
items={'F2':(f2,[10,35,157,96])}
for n,box in enumerate([[44,57,114,101],[44,193,114,236],[43,238,112,284],[44,332,116,372],[43,424,117,467]],9):items['F14_'+str(n)]=(f14,box)
for n,box in [(2,[77,312,149,349]),(3,[76,189,134,225]),(4,[79,119,142,153]),(6,[232,17,293,50]),(8,[405,17,457,46]),(10,[500,189,547,220]),(13,[499,320,554,351]),(14,[285,377,361,407]),(15,[176,370,234,406]),(16,[74,265,140,286]),(19,[491,119,538,144]),(20,[497,269,568,294])]:
 items['F15_'+str(n)]=(f15,box)
order=sorted(items);random.Random(191270).shuffle(order)
tile=Image.new('RGB',(900,6*160),'#fafafa')
draw=ImageDraw.Draw(tile)
font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',15)
labels=[]
for i,k in enumerate(order):
 a,box=items[k];img=a.crop(box)
 # Only obscure directly superposed printed captions, keeping ink protrusions if possible
 forcut={'F15_2':(316,119,137),'F15_3':(200,96,117),'F15_4':(130,87,105),'F15_13':(329,508,526),'F15_14':(386,337,350),'F15_15':(382,190,206),'F15_19':(128,504,512)}
 if k in forcut:
  bottom,l,h=forcut[k]
  drawcut=ImageDraw.Draw(img)
  drawcut.rectangle((0,0,l-box[0],bottom-box[1]),fill='white')
  drawcut.rectangle((h-box[0],0,img.width,bottom-box[1]),fill='white')
 r=min(245/img.width,123/img.height)
 img=img.resize((round(img.width*r),round(img.height*r)),Image.Resampling.LANCZOS)
 x=300*(i%3);y=160*(i//3)
 tile.paste(img,(x+int((300-img.width)/2),y+22+int((130-img.height)/2)))
 draw.text((x+5,y+4),f'{i+1:02}',fill='black',font=font)
 labels.append([i+1,k,box])
tile.save("anonymous.png")
open('packet.json','w').write(json.dumps(labels,indent=1)+'\n')
print(hashlib.sha256(open('anonymous.png','rb').read()).hexdigest())
