from sheets import H,D,sha,PAIRS,Request,urlopen,sys,re,json
import html
sources={
 'm18camp.html':'https://tulip.hort.purdue.edu/herbalimages/results.php?venn=B1',
 'm18pliny.html':'https://penelope.uchicago.edu/Thayer/L/Roman/Texts/Pliny_the_Elder/25*.html',
 'm18pliny21.html':'https://penelope.uchicago.edu/Thayer/L/Roman/Texts/Pliny_the_Elder/21*.html',
 'm18aldro.pdf':'https://aldrovandiana.it/article/download/458/275',
 'm18gd445.pdf':'https://www.gdli.it/PDF/GDLI01/GDLI_01_ocr_445.pdf',
 'm18gd446.pdf':'https://www.gdli.it/PDF/GDLI01/GDLI_01_ocr_446.pdf'
}
def acquire():
 hist={};D.mkdir(exist_ok=True,parents=True)
 for n,u in sources.items():
  f=D/n
  if not f.exists() and '--fetch' in sys.argv:
   q=urlopen(Request(u,headers={'User-Agent':'Public herbals study'}),timeout=120).read()
   f.write_bytes(q)
  hist[n]={'sha256':sha(f.read_bytes()),'url':u}
 x=(D/'m18camp.html').read_text()
 assert hist['m18camp.html']['sha256']=='024ae79cb4f3567b9a1fbadc2e1d96759b334004e98ed68286c6e48e0a6bea7f'
 out={}
 for m in re.finditer(r'<img src="\./data/images/(.*?)"',x):
  d=html.unescape(re.sub(r'\s+',' ',re.sub(r'<[^>]*>',' ',x[m.start():m.start()+1600])))
  n=re.search(r'\(Set (\d+) ',d)
  if n and int(n[1]) in PAIRS:
   n=int(n[1]); dom=m[1].split('_')[0]
   assert dom in ('nap','jac')
   assert m[1]==dom+'_'+PAIRS[n][int(dom=='nap')]+'.jpg'
   k=d.partition('Greek Name ')[-1].split('Folio ')[0].strip()
   assert 0<len(k)<60
   out[m[1]]=[n,k]
 assert len(out)==24
 assert {x[0] for x in out.values() if x[1].startswith('anagallis')}=={593,594}
 blob=json.dumps({'documents':hist,'titles':out},ensure_ascii=False,indent=1)+'\n'
 if (H/'historical.json').exists():assert (H/'historical.json').read_text()==blob
 else:(H/'historical.json').write_text(blob)
 print('verified',len(hist),'sources and',len(out),'titles')
if __name__=='__main__':acquire()
