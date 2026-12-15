from pathlib import Path
import sys,json
P=Path(sys.argv[1])
nums={'pet':[12,96],'nh':[80,96],'trin':[24],'add':[8,16],'kk':[10],'v':[31,32,39,40,47,48,55,56]}
msurl={'pet':'MS-PETERHOUSE-00106','nh':'MS-NEWNHAM-00004','trin':'MS-TRINITY-COLLEGE-O-00003-00011','add':'MS-ADD-09308','kk':'MS-KK-00005-00016'}
def build():
 ret={}
 for k,nn in nums.items():
  f='vproject.json' if k=='v' else 'MS-ADD-09308.manifest.json' if k=='add' else 'cw-'+k+'.json'
  s=json.loads((P/f).read_text())
  pp=s['items'] if k=='v' else s['sequences'][0]['canvases']
  key=lambda p:p['label']['none'][0] if k=='v' else p['label']
  for n in nn:
   for d in ['v','r']:
    label=str(n+(d=='r'))+d
    page=next(p for p in pp if key(p)==label)
    url='https://collections.library.yale.edu/iiif/2/'+page['id'].split('/')[-1] if k=='v' else page['images'][0]['resource']['service']['@id']
    w,h=page['width'],page['height']
    sh=h//3+1
    section=(0,0 if d=='r' else h-sh,w,sh)
    img=url+'/full/full/0/default.jpg' if k=='v' else url+'/'+','.join(map(str,section))+'/2000,/0/default.jpg'
    ret[k+'-'+str(n)+d]=dict(ms=k,label=label,manifest=s['id'] if k=='v' else s['@id'].replace('http:','https:'),base=url,native=[w,h],region=section,download=img)
 return ret
if __name__=='__main__':print(json.dumps(build(),indent=2))

