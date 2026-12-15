from hashlib import sha256
from pathlib import Path
import os,json
D=Path(os.environ.get("VOY_MARG_DATA","inputs"))
coords={149:('67rb7',[739,260,1535,460]),164:('73va47',[300,1740,1015,1990]),396:('185vb46',[940,1590,1790,1920]),458:('215vb58',[1025,2100,1780,2390]),459:('216ra1',[106,78,855,250]),493:('233ra20',[80,740,859,953]),881:('431rb53',[850,1990,1550,2240]),1053:('509vb30',[960,1090,1690,1360]),1055:('510va46',[268,1670,1020,1980]),1102:('534va6',[232,240,970,483])}
def report():
    return [dict(n=n,addr=a,crop_xyxy=box,url=f'https://archive.org/download/bub_gb_KFbsVhOVfasC/page/n{n}.jpg',
                 sha256=sha256((D/f'm26ia{n}.jpg').read_bytes()).hexdigest()) for n,(a,box) in coords.items()]
if __name__=='__main__':print(json.dumps(report(),indent=2))
