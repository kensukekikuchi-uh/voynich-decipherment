from contact import *
def plates(M,table):
    order=sorted((loc for loc,d in table.items() if d['target']),key=lambda x:sha(('R39trial|'+x).encode()))
    legend=[]
    zoom=1320
    for i,loc in enumerate(order,1):
        d=table[loc];b=d['xy']
        p=file(M,d)
        assert sha(p.read_bytes())==d['sha']
        im=Image.open(p)
        top=min(y for x,y,X,Y in b)-440
        bot=max(Y for x,y,X,Y in b)+440
        w=im.width
        t=Image.new('RGB',(w,bot-top),'#faf7ef')
        t.paste(im,(0,-top))
        draw=ImageDraw.Draw(t)
        font=ImageFont.truetype('DejaVuSans.ttf',38)
        for j,(x,y,X,Y) in enumerate(b,1):
            assert y<Y and x<X
            draw.rectangle([x,y-top,X-1,Y-top-1],fill='#faf7ef',outline='#21508e',width=4)
            draw.text(((x+X)//2,(y+Y)//2-top),str(j),fill='#0d2460',anchor='mm',font=font)
        image=t.resize((zoom,round(t.height*zoom/w)),Image.Resampling.LANCZOS)
        band=Image.new('RGB',(zoom,image.height+38),'#173358')
        band.paste(image,(0,38))
        draw=ImageDraw.Draw(band)
        f=ImageFont.truetype('DejaVuSans.ttf',22)
        draw.text((13,18),f'{i:02}',font=f,fill='white',anchor='lm')
        draw.line((83,19,83+round(100*zoom/w),19),fill='#FFFFFF',width=5)
        if (i-1)%3==0:stack=[]
        stack.append(band)
        if i%3==0 or i==len(order):
            canvas=Image.new('RGB',(zoom,sum(x.height for x in stack)))
            start=0
            for cell in stack:canvas.paste(cell,(0,start));start+=cell.height
            name='set'+str((i-1)//3+1)+'.jpg'
            path=M/name
            canvas.save(path,quality=94,subsampling=0)
            legend.append(dict(sheet=name,sha=sha(path.read_bytes()),rows=order[i-len(stack):i]))
    return legend
if __name__=='__main__':print(json.dumps(plates(Path(os.environ['M39']),json.loads((H/'rows.json').read_text())),indent=1))
