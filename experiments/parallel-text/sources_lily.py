from sources import *
if __name__=='__main__':
 rng={'V':(1,8),'E':(65,71),'S':(62,68)}
 source=[r for k,(f,t) in rng.items() for r in urls(k) if f<=int(r[0][1:-1])<=t]
 with cf.ThreadPoolExecutor(max_workers=4) as pool:result=[x for x in pool.map(run,source) if x]
 Path('sources_lily.json').write_text(json.dumps(result,indent=2))
 print('saved',len(result),'of',len(source))
