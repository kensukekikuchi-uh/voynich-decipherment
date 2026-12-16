"""Sensitivity to overlap with Hebrew biblical text, not a classification of quotations."""
from exact import *
import zipfile,xml.etree.ElementTree as ET
version='db6c5c9b46b8f39346f10915ddb1a70dcd429901'
def bibrefs(full=False):
 name=version+'.zip';p=Path(os.environ['VOY_SOURCE_DATA'])/name
 h=sha(p.read_bytes());assert h=='607f76d5def08654c2ef59ac1d318794cec7fcf6c9f3c6c445adfc9d35467c8a'
 meta={'archive':name,'url':'https://codeload.github.com/openscriptures/morphhb/zip/'+version,'sha256':h,'books':{}}
 lst=set();ex=None
 with zipfile.ZipFile(p)as z:
  for f in z.namelist():
   if '/wlc/'not in f or not f.endswith('.xml')or f.endswith('/VerseMap.xml'):continue
   xml=z.read(f);root=ET.fromstring(xml);nc=Counter()
   for v in root.findall('.//{*}verse'):
    nc['verses']+=1;words=[]
    for w in v.findall('./{*}w'):
     content=''.join(w.itertext()) if full else (w.text or '')
     item=re.sub('[^א-ת]','',content).translate(fold)
     if full and item!=re.sub('[^א-ת]','',w.text or '').translate(fold):
      assert [t.tag.rsplit('}',1)[1]for t in w]==['seg']
      nc['formatted_words']+=1
     if not item:nc['empty']+=1;continue
     words.append(item)
    nc['words']+=len(words);nc['pairs']+=max(0,len(words)-1)
    if v.attrib.get('osisID')=='Exod.12.2':ex=tuple(words[:2])
    lst.update(zip(words,words[1:]))
   meta['books'][Path(f).stem]={'file_SHA256':sha(xml),**nc}
 assert len(meta['books'])==39 and ex
 meta['totals']=dict(sum((Counter({s:v for s,v in n.items()if isinstance(v,int)})for n in meta['books'].values()),Counter()))
 meta['unique_pairs']=len(lst)
 return lst,meta,ex
def subset_scores(q,idx,bins,loc,cache,glob,ix,permitted):
 work={i for i in ix}
 direct=sum(i-1 in work for i,*_ in glob['witness_matches'])
 res={'n':len(ix),'unselected_feasible':len(set(permitted)-work),'main_witness':direct,'max':glob['best']}
 if direct<glob['best']:
  sub=[(k,j,pair if i in work else None)for i,(k,j,pair)in enumerate(q)]
  ss,_=trial(sub,idx,bins,loc,cache)
  ss.pop('unknown_as_free_hits')
  res['subset_proof']=ss;res['max']=ss['best']
  assert direct<=res['max']<=glob['best']
 return res
def main(full=False):
 assert sha(Path('SECOND').read_bytes())=='ff544aaf52113d1e8d392a7eb9c510f9bbb0326bf640998897e4cef2ab70cc22'
 pinned=json.loads(Path('calendar.json').read_text());initial=json.loads(Path('exact.json').read_text())
 ban,meta,ex=bibrefs(full);ref,loc=getref();rem={k:v for k,v in loc.items()if k not in ban}
 assert tuple(ref['Genesis.1.1.1:1'][13:15])==ex and ex in loc and ex not in rem
 meta['first_positive_shared']={'pair':list(ex),'scripture':'Exod.12.2','position_one_based':1,'ramban':loc[ex]}
 meta['n_unchanged_reference_unique']=len(loc);meta['n_remaining_unique']=len(rem)
 meta['n_remaining']=sum(z in rem for t in ref.values()for z in zip(t,t[1:]))
 idx=groupidx(rem)
 controls={k:calendar(k)[0]for k in ed53}
 assert controls['Torat'][1,1,3][:2]==controls['Wiki'][1,1,1][10:12]==ex
 print(meta['totals'],len(ban),len(loc),len(rem),meta['n_remaining'],flush=True)
 out={};cache={};base={}
 for k,tt in controls.items():
  base[k]=pos(tt,rem,rem)
  print(k,base[k],flush=True)
 with tempfile.TemporaryDirectory()as td:
  binaries=prep(td)
  for ed,split,rev in itertools.product(editions,[True,False],[False,True]):
   name=ed+('-S'if split else '-J')+('-R'if rev else '-F')
   rows,tags=physical(ed,split,rev);q=physq(rows)
   rec=pinned['analysis'][name];old=initial['scores'][name]
   assert sha(dump(rows).encode())==rec['lines_digest']
   d,eligible=trial(q,idx,binaries,rem,cache)
   assert d['n']==rec['n']and d['known']==d['n']-rec['missing']
   assert d['best']<=old['best']and d['local']<=old['local']
   d['Pubs']=regular(q,rem,rem);assert all(not hit for hit in d['Pubs'].values())
   d['calendars']={}
   for code,test in controls.items():
    stats,ix=matchlen(q,test,rem)
    assert ix==matchlen(q,test,loc)[1]
    subset=subset_scores(q,idx,binaries,rem,cache,d,ix,eligible)
    d['calendars'][code]={'length':stats,'native':subset,'phase':{block:phases(rows,test,rem,block)for block in ['all','1-10','11-19']}}
   print(name,d['best'],d['n_optimal'],d['unknown_as_free_hits'],[(v['length']['hits'],v['native']['max'],[w.get('min')for w in v['phase'].values()])for v in d['calendars'].values()],flush=True)
   out[name]=d
 save('full.json' if full else 'strict.json',{'analysis':out,'osmhb':meta,'actual':base,'inputs':len(cache),'alphabet':alphabet,'tiny_trials':42})
if __name__=='__main__':
 assert sys.argv[1:] in ([],['--full'])
 main(bool(sys.argv[1:]))
