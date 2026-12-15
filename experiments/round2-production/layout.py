"""Physical conjugates explicitly transcribed from Table 5: Layfield & Davis 2026."""
from pathlib import Path
import sys, os
ROOT=Path(__file__).resolve().parent
UNITS=ROOT.parent/'round2-units'
sys.path.insert(0,str(UNITS))
from prepare import DATA, photographs
BIF={
1:[(1,8),(2,7),(3,6),(4,5)],
2:[(9,16),(10,15),(11,14)], # f12 lost
3:[(17,24),(18,23),(19,22),(20,21)],
4:[(25,32),(26,31),(27,30),(28,29)],
5:[(33,40),(34,39),(35,38),(36,37)],
6:[(41,48),(42,47),(43,46),(44,45)],
7:[(49,56),(50,55),(51,54),(52,53)],
13:[(75,84),(76,83),(77,82),(78,81),(79,80)],
20:[(103,116),(104,115),(105,114),(106,113),(107,112),(108,111)] # f109,f110 lost
}
LOOKUP={f'f{n}{face}':q for q,v in BIF.items() for pair in v for n in pair for face in 'rv'}
for face in 'rv':LOOKUP[f'f13{face}']=2
PHOTOS=sorted([pg for pg in LOOKUP if (LOOKUP[pg]==20 and pg!='f116v') or
   (LOOKUP[pg]==13 and ((int(pg[1:-1])<80)==(pg[-1]=='v')))])
if __name__=='__main__':
    print(PHOTOS,flush=True)
    photographs(PHOTOS)
