"""Re-test the three claimed positions; no third-party script is imported or executed."""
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
 pub=json.loads((d/'m49more0.json').read_text())['f116v_embedded_voynich_word_profiles']['oror']
 occ=[q['folio']+'.'+q['loc_id'] for q in pub['sample_loci']]
 assert len(occ)==pub['total_occurrences']==8
 out["Attack39"]=occ
 for tr,f in [('ZL','m47fixzl.txt'),('IT','IT2a-n.txt'),('RF','RF1b-e.txt'),('VT','VT0e-n.txt')]:
  rows=[]
  for ln,t in enumerate((d/f).read_text(encoding='latin1').splitlines(),1):
   m=re.fullmatch(r'<(f[^, >]+\.\d+),.(..)>(.*)',t)
   if not m:continue
   loc,kind,s=m.groups()
   # IVTFF: preserve explicitly indicated separations across figures.
   s=s.replace('<->','.').replace('<~>','.')
   s=re.sub(r'<[^>]*>','',s).strip()
   s=re.sub(r'\[([^\]:]+):[^\]]+\]',r'\1',s)
   s=s.translate(str.maketrans('','','{}!\''))
   rows.append([loc,kind,s,ln])
  record={'n_loci':len(rows)}
  for cut in ('joined','separate'):
   hits=[];variant=[];near={}
   for loc,kind,s,ln in rows:
    field=loc.split('.')[0]
    units=s.replace(',','' if cut=='joined' else '.').split('.')
    if 'oror' in units:hits.append([loc,kind,ln])
    if field in ('f100r','f102v2') and (kind.startswith('L') or kind.startswith('P')):
     for token in units:
      if token.startswith(('oror','orar','okor')):variant.append([loc,kind,token])
    if (field=='f100r' and int(loc.split('.')[1]) in (16,17,18)) or (field=='f102v2' and int(loc.split('.')[1]) in (3,25,26,27,28,29)) or field=='f116v':
     near[loc]=units
   record[cut]={'exact':hits,'starts_in_two_folios':variant,'selected':near}
  if tr=='ZL':
   assert [h[0] for h in record['joined']['exact']]==occ
   assert record['joined']['selected']['f116v.1']==['oror','sheey']
  out[tr]=record
 older=gzip.decompress((d/'text16e6.evt.gz').read_bytes()).decode('latin1').splitlines()
 flags=re.compile(r'^<(f100r\.L3\.2[ab]|f102v2\.L1\.1|f102v2\.L3\.[1-5]|f116v\.P\.3);([A-Z])>\s+([^={ ]+)')
 old={}
 for line in older:
  m=flags.match(line)
  if m:old.setdefault(m[1],{})[m[2]]=m[3].replace('!','')
 assert set(old['f100r.L3.2b'].values())=={'orol'}
 out['1998']=old
 print(json.dumps(out,ensure_ascii=False,indent=1))
if __name__=='__main__': main()
