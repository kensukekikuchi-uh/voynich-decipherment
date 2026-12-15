"""R50: raw records, separately entered assertions, and image registration. No external code execution."""
import gzip, hashlib, json, os, re, subprocess, sys
from pathlib import Path
def main():
 d=Path(os.environ['VOY_MARG_DATA'])
 files=json.loads(Path('sources.json').read_text())
 for f,p in files.items():
  name=d/f
  if '--get' in sys.argv and not name.exists():
   data=subprocess.check_output(['curl','-fsSL','--retry','2','--max-time','75',p['url']])
   assert hashlib.sha256(data).hexdigest()==p['sha256'], f
   with name.open('xb') as out: out.write(data)
  assert hashlib.sha256(name.read_bytes()).hexdigest()==p['sha256'],f
 out={}
 import ast
 from PIL import Image,ImageChops,ImageStat
 assert hashlib.sha256(Path('PLAN.md').read_bytes()).hexdigest()=='83a950ba3c220e53566a43785f27f2e892004e32ba2de499576bbb4298b962ff'
 target='poldchody'
 pub=json.loads((d/'m49more0.json').read_text())
 val=pub['f116v_german_latin_to_voynich_structural_mapping'][0]
 val2=json.loads((d/'m49more1.json').read_text())['bilingual_f116v_clause_synthesis']['line1_right_anchor']
 assert val2['inscription']==target and target in val['text']
 # Test whether published statements are constants in the AST. Do not import or run.
 literals={}
 for i,piece in [(0,val['text']),(1,val2['inscription']),(1,val2['exact_manuscript_match'])]:
  src='m50auth%d.py'%i
  lines=[a.lineno for a in ast.walk(ast.parse((d/src).read_text())) if isinstance(a,ast.Constant) and a.value==piece]
  assert lines
  literals.setdefault(src,[]).append(lines)
 group=pub['f116v_embedded_voynich_word_profiles'][target]
 assert group['total_occurrences']==1
 out["author"]={'comparison_claim_source_lines':literals,'quoted_record_id':val['f116v_line'],'script':val2['script'],'only_hit_in_published_profile':group['sample_loci'][0]}
 out['author']['embedded_f116v_notices']={k:[s for s in v['f116v'] if s.startswith('<f116v.')] for k,v in pub['cross_transliteration_lines'].items() if 'f116v' in v}
 for tr,f in [('ZL','m47fixzl.txt'),('IT','IT2a-n.txt'),('RF','RF1b-e.txt'),('VT','VT0e-n.txt')]:
  rows=[]
  for ln,t in enumerate((d/f).read_text(encoding='latin1').splitlines(),1):
   m=re.fullmatch(r'<(f[^, >]+\.\d+),.(..)>(.*)',t)
   if not m:continue
   loc,kind,s=m.groups()
   s=s.replace('<->','.').replace('<~>','.')
   s=re.sub(r'<[^>]*>','',s).strip()
   s=re.sub(r'\[([^\]:]+):[^\]]+\]',r'\1',s)
   s=s.translate(str.maketrans('','','{}!\'')) # unknowns retained
   rows.append([loc,kind,s,ln])
  record={'n_loci':len(rows)}
  for cut in ('joined','separate'):
   hits=[]; near={};within=[]
   for loc,kind,s,ln in rows:
    units=s.replace(',','' if cut=='joined' else '.').split('.')
    for n,u in enumerate(units,1):
     if target==u:hits.append([loc,kind,ln,n])
     if target in u and u!=target:within.append([loc,kind,ln,n])
    if loc=='f11v.1' or loc.startswith('f116v.'): near[loc]=[ln,units[:3]]
   record[cut]={'exact':hits,'longer_tokens':within,'selected':near}
  if tr=='ZL':
   record['marginal_comment']=[[n,x[x.index('porta<d>'):].strip()] for n,x in enumerate((d/f).read_text().splitlines(),1) if x.startswith('#') and 'porta<d>' in x]
  out[tr]=record
 txt=gzip.open(d/'text16e6.evt.gz','rt',encoding='latin1').read().split('\n')
 out['1998']={'mentions':[[n,t.split('>')[0]+'>' if t.startswith('<') else '#'] for n,t in enumerate(txt,1) if target in t],
              'Roman_comment':[[n,t[t.index('porta8'):]] for n,t in enumerate(txt,1) if 'porta8' in t],
              'f116v_loci':[[n,t.split('!')[0].strip()] for n,t in enumerate(txt,1) if t.startswith('<f116v.')]}
 # Diagnostic count only: mimic the publicly available joined tokenizer for pol.
 pol=[]
 for raw in (d/'m47fixzl.txt').read_text().splitlines():
  m=re.match(r'^<([^.>]+)\.([^,>]+),([^>]+)>\s*(.*)$',raw)
  if not m:continue
  body=m[4]
  tokens=[]
  for t in re.split(r'[.\s]+',re.sub(r'<!.*?>','',body)):
   t=re.sub(r'<[^>]+>','',t)
   t=re.sub(r'\[([^:\]]+):[^\]]+\]',r'\1',t)
   t=t.translate(str.maketrans('','','[]?!*,\'')).strip()
   if t:tokens.append(t)
  pol.extend((w,i==0,'<%>' in body) for i,w in enumerate(tokens) if w.startswith("pol"))
 out['diagnostic']={}
 for mode,items in [('standalone',[a for a in pol if a[0]=='pol']),('prefix_including_standalone',pol)]:
  out['diagnostic'][mode]={'count':len(items),'first':sum(i for w,i,j in items),'first_and_marker':sum(i and j for w,i,j in items)}
 assert out['diagnostic']['standalone']['count']==pub['f116v_embedded_voynich_word_profiles']['pol']['total_occurrences']
 assert out['diagnostic']['standalone']['first']==pub['f116v_embedded_voynich_word_profiles']['pol']['line_initial_count']
 out['images']={}
 for n,f,rect in [(1,'1006097.jpg',(755,1910,1625,2110)),(2,'1006277.jpg',(1370,286,2550,434))]:
  im=Image.open(d/f)
  cut=Image.open(d/('m50crop%d.jpg'%n))
  diff=ImageChops.difference(im.crop(rect).convert('RGB'),cut.convert('RGB'))
  assert cut.size==(rect[2]-rect[0],rect[3]-rect[1])
  out['images'][f]={'size':im.size,'region':rect,'Yale_IIIF_crop_vs_full_image_crop_mean_abs_diff_RGB':[round(x,2) for x in ImageStat.Stat(diff).mean]}
 for f in ('mn-116-psc.jpg','mn-116-pca.jpg'):
  out['images'][f]={'size':Image.open(d/f).size,'rotate_180':f.endswith('psc.jpg'),'region_after_rotation':[4010,720,6125,1150]}
 print(json.dumps(out,ensure_ascii=False,indent=2))
if __name__=="__main__":main()
