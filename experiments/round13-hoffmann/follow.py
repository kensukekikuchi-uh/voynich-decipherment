"""Checks secondary prediction; no other plant searches.
Run: python -B follow.py pub.html dir_with_IVTFF glyph-map.zip > follow.json
"""
from analyze import *
import statistics
from zipfile import ZipFile
def gapfile(zpath):
 with ZipFile(zpath)as z:
  src=z.read('glyph-map/letters.tsv')
 assert hashlib.sha256(src).hexdigest()=='a1db678831f4b914f764a9a83b30e5a00a065928ac5bc58449596dcd8dc8fe23'
 letters=[]
 for row in src.decode().splitlines():
  if not row.startswith('f3r.'):continue
  wid,n,ev,tr,_,count,x0,y0,x1,y1,x,y=row.split('\t')
  i,j=map(int,wid.replace('.w','.').split('.')[1:])
  letters.append((i,j,int(n),ev,int(x0),int(x1)))
 assert letters==sorted(letters)
 refs={True:[],False:[]}; gaps=[]
 for a,b in zip(letters,letters[1:]):
  if a[0]!=b[0]: continue
  split=a[1]!=b[1]
  value=b[4]-a[5]
  if a[0]==6:
   gaps.append({'w':a[1],'c':a[2],'a':a[3],'b':b[3],'xend':a[5],'xstart':b[4],'gap':value,'between':split})
  else:refs[split].append(value)
 target=next(x['gap']for x in gaps if(x['w'],x['c'])==(4,4))
 assert target==7
 return {'line6':gaps,'target':target,'other_lines':{('between' if k else 'within'):{'n':len(r),'ge':sum(y>=target for y in r),'le':sum(y<=target for y in r),'median':statistics.median(r)}for k,r in refs.items()}}
def news(pages,root,gap):
 g=Grammar(pages)
 assert hashlib.sha256('\f'.join(pages[1:]).encode()).hexdigest()=='a049c3e318299e3bba03165b0ba076463de66d7a1f329f0d28c4465ef6d54cb1'
 txt=lambda n:re.sub(' +',' ',''.join(chr(ord(c)-0xf000)if '\uf000'<=c<='\uf0ff'else c for c in pages[n])).strip()
 found={n:txt(n).count('Roman mint')for n in range(1,len(pages))if 'Roman mint' in txt(n)}
 assert found=={29:1,34:1,93:1,118:1,142:2,183:1,213:1,216:2},found
 raw=re.findall('[\uf021-\uf0ff]+',pages[29].split('6th line')[1].split('Roman mint')[0])
 code=[''.join(chr(ord(k)-0xf000) for k in x) for x in raw]
 assert code==['91kam','1oy','Kop','okae8ap'],code
 words=[eva(w)for w in code]
 assert words==['ychtaiin','chor','cthom','otaldam']
 assert txt(213).startswith('f101v (part), 1st row, 3rd label, okae, rnmt, Roman mint')
 assert 'leaf cones' in txt(213)
 assert 'Roman mint (rnmt), okae' in txt(118)
 assert 'f89r2' in txt(216) and txt(216).rindex('Roman mint')<txt(216).index('f100v')
 assert 'recipe 11' in txt(34) and txt(34).index('recipe 11')<txt(34).index('Roman mint')<txt(34).index('recipe 12')
 out={'mentions':found,'f3r6_printed_glyphs':code,'f3r6_EVA':words,'MS408':{},'geometry':gapfile(gap)}
 for f in FILES:
  fixed=[('f3r.6','P'),('f101v.1','L'),('f101v.2','L'),('f101v.3','L'),('f101v.4','L')]
  surviving={}
  for loc,r,ww,miss in native(root/f):
   if (loc,r[1])not in fixed:continue
   surviving[loc]={'role':r,'excluded':miss,'word':ww,'preferred_I':[[eva(a[0]) for a in g.best(g.parses(w))]for w in ww]}
  assert len(surviving)==5
  orig=surviving['f3r.6']['word']
  out['MS408'][f]={'rows':surviving,'match_all_four_words':words==orig,
        'match_letters_without_spaces':''.join(orig)==''.join(words),
        'I_otal_at_declared_third_label':surviving['f101v.3']['preferred_I']==[['otal']],
        'I_otal_at_second_label_diagnostic_only':surviving['f101v.2']['preferred_I']==[['otal']]}
 sel=['otaldam','otol','otal','otaldy','dam','otalsy','otalam']
 out['inventory']={w:g.summary(w) for w in sel}
 out['appendix']={k:[x for x in appendices(pages,k) if x[0] in sel]for k in ('A','B')}
 return out
if __name__=='__main__':
 print(json.dumps(news(doc(sys.argv[1]),Path(sys.argv[2]),sys.argv[3]),indent=1))

