"""Register repository copies of four scenes to the Yale scans, by frame and image texture only.
No manual shift based on proposed word, no glyph labels during comparison.
"""
from pathlib import Path
from fetch import run as verify
from PIL import Image
import numpy as np, sys, json
D=Path(sys.argv[1]);verify(D)
def corr(f,g):
    a=f.astype(np.float64);b=g.astype(np.float64)
    a=a-a.mean();b=b-b.mean()
    return round(float((a*b).sum()/np.sqrt((a*a).sum()*(b*b).sum())),5)
def high(a):
    # Contrast on writing, not correlations of nearly white margins.
    return a[1:].astype('float64')-a[:-1].astype('float64')
def rgb(a):return np.asarray(a.convert('RGB'))
def registration(raw,facsimile):
    page=Image.open(D/raw).convert('L')
    image=Image.open(D/facsimile)
    g=np.asarray(image.convert('L'))
    y,x=np.where((g<225)&(np.arange(g.shape[0])[:,None]>180))
    x0,x1,y0,y1=map(int,(x.min(),x.max()+1,y.min(),y.max()+1))
    w=x1-x0;h=y1-y0
    # within ±3 pixels of threshold extents for fax compression; use *upper quarter*
    # of frame for selecting registration, next half for validation only
    top=(int(h*.10),int(h*.25),int(w*.10),int(w*.90))
    test=(int(h*.25),int(h*.75),int(w*.1),int(w*.9))
    def cut(a,rect):
        y,Y,x,X=rect;return a[y:Y,x:X]
    gt=high(cut(g[y0:y1,x0:x1],top))
    best=(-100,)
    # resized images are essentially reproductions, no perspective fitting
    for dw in range(-4,3):
      for dh in range(-4,3):
        candidate=np.asarray(page.resize((w+dw,h+dh),Image.Resampling.LANCZOS))
        # Search for whole-pixel offsets only within a common upper ROI, for validation use unchanged fit
        for dx in range(-2,4):
            for dy in range(-2,4):
                box=tuple(v-(dy if k<2 else dx) for k,v in enumerate(top))
                fit=corr(gt,high(cut(candidate,box)))
                if fit>best[0]:best=fit,dw,dh,dx,dy
    fit,dw,dh,dx,dy=best
    left=x0+dx;top0=y0+dy;W=w+dw;H=h+dh
    j=np.asarray(page.resize((W,H),Image.Resampling.LANCZOS))
    true=cut(j,tuple(v-(dy if k<2 else dx) for k,v in enumerate(test)))
    pred=cut(g[y0:y1,x0:x1],test)
    # offsets preserve content, test against shifting away from the selected registration
    unrelated=np.roll(true,25,axis=1)
    res={'yale_size':list(page.size),'git_frame_xywh':[left,top0,W,H],
         'train_vertical_gradient_r':fit,'test_gray_r':corr(pred,true),
         'test_vertical_gradient_r':corr(high(pred),high(true)),
         'offset_25px_vertical_gradient_r':corr(high(pred),high(unrelated))}
    if facsimile=='root187.jpg':
        a=rgb(image)
        y,x=np.where((a[:,:,0]>180)&(a[:,:,1]<115)&(a[:,:,2]<115))
        def bbox(x,y):
            return [int(v) for v in [x.min(),y.min(),x.max()+1,y.max()+1]]
        region=bbox(x,y)
        xA,yA,xB,yB=region
        res['red_pixels']=len(x)
        res['red_git_xyxy']=region
        res['red_yale_xyxy']=list(map(round,[(xA-left)*page.width/W,(yA-top0)*page.height/H,
                             (xB-left)*page.width/W,(yB-top0)*page.height/H]))
        other=Image.open(D/'other187.jpg')
        u=rgb(other)
        res['alt187_red_pixels']=int(((u[:,:,0]>180)&(u[:,:,1]<115)&(u[:,:,2]<115)).sum())
        S=np.s_[yA-24:yA-3,xA:xB+4] # just above the line in both files
        res['alt187_marked_word_gray_r']=corr(g[S],np.asarray(other.convert('L'))[S])
        res['yale_marked_word_gray_r']=corr(g[S],j[(yA-24-top0):(yA-3-top0),(xA-left):(xB+4-left)])
        res['yale_marked_word_gray_shift25_r']=corr(g[S],j[(yA-24-top0):(yA-3-top0),(xA-left+25):(xB+4-left+25)])
    return res
if __name__=='__main__':
    pairs=[('f101v+f102r-part.jpg','root181.jpg'),('f104v.jpg','root187.jpg'),
           ('f105v.jpg','root189.jpg'),('f115r.jpg','page-204.jpg')]
    print(json.dumps({a:registration(a,b) for a,b in pairs},indent=2,sort_keys=True))
