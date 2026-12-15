from rows import row
from geometry import method, median, check
from other import second
def two():
 r=second()
 ext=row('f99r',[2350,1030,2702,1480],['f99r.27'])
 fig=[(388,76,522,369,467,114),(505,76,748,356,644,115),(748,103,941,377,842,204),(953,92,1205,383,1068,150),(1200,92,1665,353,1280,137),(1640,86,1877,379,1792,172),(1808,70,2410,392,2017,178)]
 pos=r['positions'].copy()
 pos['f99r.22']=(829,67,1000,122) # low-resolution estimate only, off-index
 pos=dict(sorted(pos.items()))
 h=median(b[3]-b[1] for b in pos.values())
 assert len(pos)==8 and len(fig)==7 and len(pos)!=len(fig)
 contrasts=[]
 for i,(site,(x0,y0,x1,y1)) in enumerate(pos.items()):
  center=[(x0+x1)/2,(y0+y1)/2]
  near=method([center[0]],[[(a+c)/2] for a,b,c,d,u,v in fig])
  join=method(center,[(u,v) for a,b,c,d,u,v in fig])
  contrasts.append(dict(site=site,center=center,observed_order=i+1,ordinal=None,horizontal=near,attachment=join,eligible=False))
 return dict(source=r,extension=ext,height=h,limits_and_join_xy=fig,contrasts=contrasts,
  note='The second row of f99r between the two P0 regions: 8 @Lf loci, but 7 visibly distinct drawings to right of the container. No unambiguous connectors. One figure is convolved with adjacent roots but separate stem counts remain seven. The last drawing extends into the edge crop, which shows no other independent specimen. The 22nd locus is not located in Simone; at most a provisional horizontal placement taken from the obscured thumbnail of the remaining gap. No unique ordinal assignment; no eligible sites. Geometric candidates diagnostic only.')
if __name__=='__main__':check(two(),'second')
