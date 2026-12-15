from sources import *
links['C']='https://bl.digirati.io/iiif/ark:/81055/vdc_100165162636.0x000001'
if __name__=='__main__':
 keys='4r 4v 5v 6r 7v 8r 11r 11v 12v 14r 14v 31r 31v 32r 33r 33v 45r 46r 48r 50v 267r 289v'.split()
 source=[r for r in urls('C') if r[0][1:] in keys]
 with cf.ThreadPoolExecutor(max_workers=3) as pool:result=[x for x in pool.map(run,source) if x]
 Path('sources_carrara.json').write_text(json.dumps(result,indent=2))
 print('saved',len(result),'of',len(source))
