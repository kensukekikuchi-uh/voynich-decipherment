#!/usr/bin/env python3
"""Exact surface frequencies, historical Latin control, not lemmatized senses."""
from collections import Counter
from hashlib import sha256
import json,re,sys,unicodedata,xml.etree.ElementTree as ET,zipfile
from pathlib import Path
FORMS='coles colis colem coli cole colum colium caulis caulem cauli caule caules caulium caulibus'.split()
H='6600b39f7264ed136659e36bccef6ffa88faef49177baaa02a17f5bf74df70f1'
z=Path(sys.argv[1]); assert sha256(z.read_bytes()).hexdigest()==H
with zipfile.ZipFile(z) as f:data=f.read('alcorpus_0.4.0/Avic_Canon_la.xml')
def name(e):return e.tag.split('}')[-1]
def text(e):
 n=name(e)
 if n in ('note','sic'):return ''
 if n=='choice':return text(next(ch for ch in e if name(ch)=='corr'))
 if n=='lb':return '\uFFFF' if e.attrib.get('break')=='no' else ' '
 mid=(e.text or '')+''.join(text(ch)+(ch.tail or '') for ch in e)
 return ' '+mid+' ' if n in ('head','p') else mid
def lexical(s):return re.findall(r'[^\W\d_]+',unicodedata.normalize('NFKC',s).casefold())
def measure(root):
 books=[e for e in root.iter() if name(e)=='div' and e.attrib.get('type')=='liber']
 assert len(books)==5
 freq=[Counter(lexical(re.sub(r'\s*\uFFFF\s*','',text(b)))) for b in books]
 total=sum(freq,Counter())
 return {'tokens_by_book':[sum(c.values()) for c in freq],'tokens_total':sum(total.values()),
         'form_counts_by_book_and_sum':{w:[*[c[w] for c in freq],total[w]] for w in FORMS}}
raw=data.decode()
raw_surface=measure(ET.fromstring(raw))
# Explicit printed end-of-line hyphen may carry the join instead of break="no".
linehyph=r'(?<=[^\W\d_])-\s*<lb\b[^>]*/>\s*(?=[^\W\d_])'
joined=re.sub(linehyph,'',raw)
join_surface=measure(ET.fromstring(joined))
assert raw_surface['tokens_total']==960420
spurs=[]
for m in re.finditer(r'(?<![A-Za-z])colum-\s*<lb\b[^>]*/>\s*([a-z]+)',raw,re.I):
 fol=re.findall(r'<pb\s+n="([^"]+)"',raw[:m.start()])
 spurs.append([fol[-1] if fol else None,raw.count('\n',0,m.start())+1,'colum'+m.group(1)])
assert len(spurs)==raw_surface['form_counts_by_book_and_sum']['colum'][-1]==5
assert join_surface['form_counts_by_book_and_sum']['colum'][-1]==0
print(json.dumps({'zip_sha256':H,'transcription_xml_sha256':sha256(data).hexdigest(),
 'published_source':'Gerard of Cremona Latin translation, Venice 1507 witness in Würzburg AlCorpus 0.4.0',
 'dictionary_comparison_is_uncounted':True,'surface_only_including_homographs':True,
 'marked_nonbreaking_linejoin':raw_surface,'also_join_visible_lineend_hyphens':join_surface,
 'apparent_colum_folio_xml_line_joined_form':spurs},indent=1))
