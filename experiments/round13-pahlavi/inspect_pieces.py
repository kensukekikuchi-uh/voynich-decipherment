from localize import *
from scipy.optimize import minimize
refind={'X13':[('f72r1',534,575,145,1.17)],'X18':[('f73v',336,626,189,2.4)],'X08':[('f72r1',131,452,0,2.32)]}
def manual(k,name,x0,y0,theta,s):
 p=tight(k);src=frame(name)
 fn=corrraw(ni.gaussian_filter(src,2.),p)
 start=[]
 for a in np.arange(theta-27.,theta+28.,5.):
  for r in s*np.arange(.55,1.65,.10):
   for q in range(-48,49,16):
    x1=x0+q*np.cos(np.radians(theta));y1=y0+q*np.sin(np.radians(theta))
    for f in (-15,0,15):
     v=np.array([x1-f*np.sin(np.radians(theta)),y1+f*np.cos(np.radians(theta)),np.radians(a),np.log(r)])
     start.append([fn(v),v])
 top=sorted(start,key=lambda t:t[0])[:12]
 refined=[]
 fix=np.array([[0.,0.,0.,0.],[6,0,0,0],[0,6,0,0],[0,0,.085,0],[0,0,0,.075]])
 for _,v in top:
  r=minimize(fn,v,method='Nelder-Mead',options={'initial_simplex':v+fix,'maxiter':130})
  refined.append([r.fun,r.x])
 q=min(refined,key=lambda x:x[0])[1]
 r=minimize(corrraw(src,p),q,method='Nelder-Mead',options={'initial_simplex':q+fix*.4,'maxiter':120})
 x0,y0,th,ls=r.x
 return [round(float(-r.fun),4),round(float(x0),1),round(float(y0),1),round(float(np.degrees(th)%360),2),round(float(np.exp(ls)),4)]
def view(k,name,values):
 p=tight(k)
 src=np.array(Image.open(O/(name+'-raw.png')).convert('RGB'))
 rho,x0,y0,th,sc=values
 h,w=p.shape
 x=np.arange(w)+.5-w/2;y=(np.arange(h)+.5-h/2)[:,None]
 c,s=sc*np.cos(np.radians(th)),sc*np.sin(np.radians(th))
 pos=np.stack([s*x+c*y+y0,c*x-s*y+x0])
 aligned=np.stack([ni.map_coordinates(src[:,:,i],pos,order=1) for i in range(3)],axis=2)
 return Image.fromarray(aligned)
def tab(recs,path,span=320):
 hh=145;wi=span*2+150; n=len(recs)
 out=Image.new('RGB',(wi,n*hh),'#ecede9');dr=ImageDraw.Draw(out)
 for i,(k,name,values) in enumerate(recs):
  p=Image.fromarray(tight(k).astype('uint8')).convert('RGB')
  warp=view(k,name,values)
  y=i*hh
  scale=min((span-12)/p.width,(hh-12)/p.height)
  z=int(p.width*scale),int(p.height*scale)
  dr.text((10,y+16),k+' / '+name+'\n'+str(values[0])+'\n'+str(values[3])+' deg',fill='black',font=ImageFont.load_default(size=17))
  for j,im in enumerate((p,warp)):out.paste(im.resize(z),(145+span*j+(span-z[0])//2,y+(hh-z[1])//2))
 out.save(path)
if __name__=='__main__':
 records=[]
 for k in C:
  r=json.loads((O/(k+'.json')).read_text())
  records.extend((k,n,v[0]) for n,v in r.items())
  for row in refind.get(k,[]):
   values=manual(k,*row)
   records.append((k,row[0],values))
   print(k,row[0],values,flush=True)
 for j in range(0,len(records),10):tab(records[j:j+10],O/f'board{j}.png')
 (H/'localization.json').write_text(json.dumps(records,indent=1)+'\n')

