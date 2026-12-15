from score import *
from extract import tab,MAP_SHA
import os,re,hashlib,zipfile
def completeness():
 meta=json.loads(Path('transcription_sources.json').read_text())['ZL'];n=meta['source']
 path=next(p for p in [Path(os.environ.get('IVTFF_DIR','.'))/n,Path('..')/n,Path('../structure')/n] if p.exists())
 assert hashlib.sha256(path.read_bytes()).hexdigest()==meta['sha256']
 fn=Path(os.environ.get('GLYPH_MAP','/tmp/vm-units/glyph.zip'))
 assert hashlib.sha256(fn.read_bytes()).hexdigest()==MAP_SHA
 expected={};known={}
 for row in path.read_text(encoding='latin1').splitlines():
  m=re.fullmatch(r'<(f[^.>]+)\.(\d+),.P0>\s*(.*)',row)
  if not m or m[1] not in STARS:continue
  k,num,s=m.groups()
  body=re.sub(r'<[^>]*>','',s.replace('<->','.'))
  expected[k+'.'+num]=len(body.strip('.').split('.'))
 with zipfile.ZipFile(fn) as z:
  for r in tab(z,'words'):
   l=r['locus']
   if l in expected and r['ink_x1']:
    known[l]=max(known.get(l,0),int(r['word']))
 assert len(expected)==1080
 return {k:[n for n,*_ in g if expected[k+'.'+str(n)]!=known.get(k+'.'+str(n))] for k,g in LINES.items()}
def compare(end_bad):
 summary={};entire={}
 for fix in (False,True):
    tag='complete' if fix else 'unfiltered'
    out={};allrows={}
    for k,g in LINES.items():
      chosen=assign([r[1]for r in g],STARS[k])['rows']
      a=metadata(k,chosen)
      if fix:
        for r in a:
            if r['line']-1 in end_bad[k]:r['blank']=None
      valid=[r for r in a if r['tag'] or r['initial']!=0 or r['blank']!=0 or r['position'] is None]
      out[k]=dict(slots=len(valid),uncovered=max(0,len(STARS[k])-len(valid)),stars=len(STARS[k]),
                  both=[r['line'] for r in a if not r['tag'] and r['initial'] and r['blank']])
      allrows[k]=a
    summary[tag]={k:out[k] for k in TARGET}
    summary[tag]['total_uncovered']=sum(out[k]['uncovered'] for k in TARGET)
    summary[tag]['extra_uncovered_equal']=sum(out[k]['uncovered'] for k in EQUAL)
    summary[tag]['comparison']=sample(allrows,TARGET)['non_tag_star_vs_other']
    summary[tag]['reference']=sample(allrows,EQUAL)['tag_vs_non']
 return summary
if __name__=='__main__':
 a=completeness()
 print('missing',sum(map(len,a.values())),{k:a[k]for k in TARGET})
 b=compare(a);print(b)
 Path('completeness.json').write_text(json.dumps(dict(uncertain=a,tests=b),indent=2)+'\n')
