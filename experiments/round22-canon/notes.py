from chart import *
def notes():
 im=Image.open(source('1006222.jpg')).convert('RGB')
 points=[(565,2607,'35.2a'),(1627,2704,'38.2a'),(1742,2829,'39.6a'),(1250,2707,'37.6y'),(1716,2698,'38.6y'),(1793,2823,'39.8y'),(604,2598,'35.4o'),(1671,2699,'38.4?')]
 R=random.Random(120741);R.shuffle(points)
 out=Image.new('RGB',(800,490),'#efefef');draw=ImageDraw.Draw(out)
 for i,(x,y,_)in enumerate(points):
  w=im.crop((x-28,y-25,x+28,y+45))
  u=i%4*200+100;v=i//4*245
  out.paste(w.resize((160,200),Image.Resampling.LANCZOS),(u-80,v+22))
  draw.text((u-90,v+4),str(i+1).zfill(2),fill='black')
  for j in [v+4,v+224]:draw.rectangle((u-2,j,u+2,j+15),fill='#b82323')
 return out,points
if __name__=='__main__':
 lock()
 out,points=notes();save('notes.json',points)
 out.save(D/'m22pool.png');print(sha((D/'m22pool.png').read_bytes()))
