"""Vocabulary use within one medieval Hebrew commentary. Public Sefaria Vocalized Edition, Hebrew only."""
from pathlib import Path
from hashlib import sha256
import json,subprocess,sys,unicodedata,re,os,html
from collections import Counter
from concurrent.futures import ThreadPoolExecutor
D=Path(__file__).resolve().parent;C=Path(os.environ.get('LEAF_CACHE','/tmp/voy_rv'))
LABELS='ביון ביוון בערב בלשון_יון בלשון_ערבי בערבי ביוונית ביונית'.split()
BOOK={'Genesis':49,'Exodus':40,'Leviticus':27,'Numbers':36,'Deuteronomy':34}
def sha(b):return sha256(b).hexdigest()
def get(book):
 u='https://www.sefaria.org/api/v3/texts/Ramban_on_'+book+'?version=hebrew%7CSefaria%20Vocalized%20Edition'
 path=C/('han-'+book+'.json')
 if book=='Exodus' and not path.exists()and (C/'hsearch5.json').exists():path=C/'hsearch5.json'
 if not path.exists():
  if '--fetch' not in sys.argv:raise FileNotFoundError(path)
  C.mkdir(parents=True,exist_ok=True)
  b=subprocess.check_output(['curl','-fsSL','--max-time','240','--retry','2',u])
  assert json.loads(b).get('ref')=='Ramban on '+book
  with path.open('xb')as f:f.write(b)
 j=json.loads(path.read_text());v=j['versions'][0];rows=v['text']
 assert j['ref']=='Ramban on '+book and v['versionTitle']=='Sefaria Vocalized Edition' and v['language']=='he' and v['license']=='CC0'
 assert len(rows)==BOOK[book] and j['sections']==j['toSections']==[]
 h=sha(json.dumps(rows,ensure_ascii=False,separators=(',',':')).encode('utf-8'))
 return book,rows,dict(url=u,chapters=len(rows),hash_hebrew_json=h,edition=v['versionTitle'],license=v['license'])
def clean(s):
 s=html.unescape(re.sub(r'<[^>]*>','',s));s=''.join(c for c in unicodedata.normalize('NFC',s) if not unicodedata.category(c).startswith('M'))
 return re.findall('[א-ת]+',s)
def search(words):
 for idx,t in enumerate(words):
  for key in LABELS:
   first,*tail=key.split('_')
   if t not in {first,'ו'+first} or words[idx+1:idx+1+len(tail)]!=tail:continue
   yield idx,key
def main():
 assert sha((D/'HISTORIC.md').read_bytes())=='6ea8b8a402db221a26336fe33706acf1c7fa3c6ef66eae3475295cacf534321f'
 metadata={};sums={'seen':Counter(),'test':Counter()};stats={k:Counter()for k in sums};obs=[]
 with ThreadPoolExecutor(max_workers=2) as ex:
  for book,rows,meta in ex.map(get,BOOK):
   metadata[book]=meta
   for ch,chapter in enumerate(rows,1):
    for v,verse in enumerate(chapter,1):
     for r,comment in enumerate(verse,1):
      words=clean(comment)
      if not words:continue
      split='seen' if book=='Exodus' and ch==30 and v in (23,34) else 'test'
      stats[split]['units']+=1;stats[split]['words']+=len(words)
      for i,k in search(words):
       said=(i>0 and words[i-1]in ('אמר','ואמר'))
       idx=f'{book}.{ch}.{v}.{r}'
       loc='https://www.sefaria.org/Ramban_on_'+idx+'?lang=he'
       obs.append(dict(split=split,loc=idx,start=i+1,form=k,after_said=said,ref=loc))
       sums[split][k]+=1
       if '--inspect' in sys.argv:print(idx,k,' '.join(words[max(0,i-5):i+6]))
 out=dict(anchors=metadata,descriptive=stats,counts={s:{k:stats[k]for k in LABELS}for s,stats in sums.items()},occurrences=obs)
 print(out['descriptive'],out['counts'],sum(a['after_said']for a in obs),flush=True)
 dst=D/'historic.json';text=json.dumps(out,ensure_ascii=False,indent=2)+'\n'
 if dst.is_file():assert dst.read_text()==text,'Historical source changed'
 else:dst.write_text(text)
if __name__=='__main__':main()
