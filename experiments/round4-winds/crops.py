from fetch import *
from PIL import Image
import sys
def prep():
 a=Image.open(C/'1006195.jpg')
 assert a.size==(5059,3753)
 R={'NW':(190,100,785,669),'NE':(2025,80,2540,632),'SE':(1900,2285,2497,2980),'SW':(80,2080,675,2864),'centre':(1090,1020,1715,1680)}
 for f,b in R.items():a.crop(b).save(C/(f+'h.jpg'),quality=97)
 for n,b in [('hi1v',(145,1390,1000,2215)),('hi2r',(775,80,1580,861)),('hi2r',(775,807,1605,1620))]:
  a=Image.open(C/(n+'.jpg'));print(n,a.size,b)
  a.crop(b).save(C/(n+str(b[1])+'.jpg'),quality=97)
if __name__=='__main__':prep()
