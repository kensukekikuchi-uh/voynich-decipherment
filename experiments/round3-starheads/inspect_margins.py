"""Contact sheets for direct, non-OCR left-margin counting; no scans included."""
from inventory import C,candidates
from PIL import Image,ImageDraw,ImageFont
def strips(group,left=.03,right=.265):
    w=180;h=1260
    out=Image.new('RGB',(w*len(group),h+28),'#eeeeee')
    d=ImageDraw.Draw(out);font=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf',16)
    for i,p in enumerate(group):
        if not (C/(p+'.jpg')).exists():continue
        im=Image.open(C/(p+'.jpg'));w0,h0=im.size
        q=im.crop((int(w0*left),0,int(w0*right),h0))
        q=q.resize((w-2,h),Image.Resampling.LANCZOS)
        out.paste(q,(i*w,28));d.text((i*w+32,3),p,fill='black',font=font)
        for y in range(0,1600,100):
            z=28+int(y*h/1600);d.line([(i*w,z),(i*w+5,z)],fill='red',width=1)
    out.save(C/(group[0]+'_set.jpg'),quality=94)
if __name__=='__main__':
    groups=[p[0] for p in candidates()[1]]
    for i in range(0,len(groups),6):strips(groups[i:i+6])
    strips(['f112v','f116r'],.16,.40)
    strips(['f114v','f114r','f115r'],0,.24)
    strips(['f116r'],0,.24)
