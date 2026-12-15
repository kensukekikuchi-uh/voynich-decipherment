"""Create integral witnesses for each of 60 fixed relative clocks. No external script is executed."""
from grid import SIGNS,grids,target_lists
from recover import listed
from clock_lp import search
from proof import lower
from pathlib import Path
import gzip,json
def main():
    masks=grids()[0]
    for label,supplied in target_lists()[0].items():
        for arm in ('first','single','both'):
            package={}
            for d in (1,-1):
                for k in range(30):
                    positions={s:[supplied[s][(d*j-k+23)%30]for j in range(30)]for s in SIGNS}
                    if (d,k)==(1,23):assert positions==supplied
                    rows=listed(masks[arm],positions,SIGNS)
                    try:obj=search(rows,True,1,6,strong=True)
                    except ArithmeticError:
                        from fit import best
                        witness=best(rows,'freeo',limit=30)
                        if witness['score']==len(rows):obj={'feasible':witness['picks']}
                        else:obj={'unresolved':True}
                    package[f'{d},{k}']=obj
            body=json.dumps(package,separators=(',',':')).encode()
            Path(label+'_'+arm+'.json.gz').write_bytes(gzip.compress(body,compresslevel=9,mtime=0))
            print(label,arm,len(package),sum(isinstance(p,dict)and 'feasible'in p for p in package.values()),sum(isinstance(p,dict) and 'unresolved'in p for p in package.values()),flush=True)
if __name__=='__main__':main()
