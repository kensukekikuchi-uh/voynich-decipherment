"""Audit exactly one book location. No target-page text is decoded or searched.
The two anatomical boxes are conservative visual upper/lower bounds; not MLA predictions.
"""
from pathlib import Path
from hashlib import sha256
from collections import Counter
import sys,re,json,fitz
from PIL import Image
D = Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/'round12-hannig-terms'))
import plates
sys.path.insert(0,str(D.parent/'round5-face-repeat'))
import triples
for r in (D/'START').read_text().splitlines():
 h,n = r.split('  ',1)
 assert sha256((D/n).read_bytes()).hexdigest()==h,n
out={}
f=fitz.open(plates.get('hannig.pdf',plates.HURL,plates.HKEY)); assert len(f)==64
spans=[s for b in f[55].get_text('dict')['blocks'] for l in b.get('lines',[]) for s in l['spans']]
word,=[s for s in spans if s['font']=='Voynich-1.01' and 720<s['bbox'][1]<723]
printkey=''.join(chr(ord(t)-0xf000)for t in word['text'])
assert printkey=='ohoh1o8*'
phon=spans[spans.index(word)+1]
assert word['font']!=phon['font'] and phon['text'].startswith(' ekek:eb? ')
out['author'] = dict(pdf=plates.HURL,sha256=plates.HKEY,pdf_page=56,printed_page=55,bbox_pt=word['bbox'],
 code_points=['U+%04X'%ord(u)for u in word['text']],font=word['font'],keyboard=printkey,
 next_span_font=phon['font'],phonetic=phon['text'].split()[0],keyboard_chart='https://www.voynich.nu/img/extra/v101a.jpg')
url='https://www.voynich.nu/software/ivtt/IVTFF_format.pdf'
h='7ac9c4a82064763cac8767cca6f661cc4e1b4503ab9342acc03032ddb6939d49'
doc=fitz.open(plates.get('ivtff.pdf',url,h,D.parent.parent/'voy_language/ivtff.pdf'))
assert 'same line as the previous item' in doc[21].get_text() and 'single unreadable character' in doc[23].get_text()
out['format']=dict(url=url,sha256=h,locator_page=22,uncertain_page=24)
record={}
for face,(ident,h,alt) in dict(f8r=(1006090,'2dfbbfab02ca4220a7ad1ade4b6be69d0401df9a64762e3883ffa87640e07e7e',Path('/tmp/vm-units/raw/f8r.jpg')),f2v=plates.SCANS['f2v']).items():
 url='https://collections.library.yale.edu/iiif/2/%s/full/full/0/default.jpg'%ident
 im=Image.open(plates.get(f'{ident}.jpg',url,h,alt))
 record[face]=dict(url=url,sha256=h,native_size=im.size)
assert record['f8r']['native_size']==(2660,3719)
# Predeclared physical-attachment test uses an overly permissive letter-height bound:
# entire word box from tallest ascender to descender plus extra whitespace.
a,b,c,d=1735,2080,2110,2235
blade_below=1600
assert b-blade_below>2*(d-b)
record['f8r'].update(overview_box=[783,985,2133,2305],paragraph_middle_end=[1184,1812,2119,2278],
  word_box=[a,b,c,d],conservative_last_y_of_upper_blades=blade_below,min_vertical_gap_px=b-blade_below,
  twice_entire_word_height_px=2*(d-b),visually_traced_leader=False)
out['scans']=record
# Read the target folio's locator headers only. Only the author-side locus is read as text.
editions={}
for name,expected in [('GC2a-n.txt',printkey),('ZL3b-n.txt','okokchodg'),('IT2a-n.txt','okokchodm')]:
 loc={'f8r':{},'f2v':{}};token=None
 for line in triples.source(name).read_bytes().splitlines():
  m=re.match(rb'^<(f8r|f2v)\.(\d+),(.)([A-Z][a-z0-9])>',line)
  if not m:continue
  face,n,sep,t=[k.decode('ascii') for k in m.groups()]
  assert n not in loc[face];loc[face][n]=t
  if face=='f8r' and n=='13':
   assert sep=='=' and t=='Pt'
   token=line[m.end():].strip().removesuffix(b'<$>').decode('ascii')
 assert token==expected,(name,token)
 assert loc['f2v']=={str(i):'P0'for i in range(1,9)}
 assert loc['f8r']=={str(i):('Pt' if i in {8,13,21} else 'P0')for i in range(1,22)}
 editions[name]=dict(url='https://www.voynich.nu/data/'+name,sha256=triples.HASH[name],source_locus='f8r.13',source_word=token,
 counts={face:Counter(d.values())for face,d in loc.items()},Pt_f8r=[i for i,t in loc['f8r'].items() if t=='Pt'])
out['edition_audit']=editions
out['result']=dict(same_role_pairs=0,score=None,target_text_tested=False,reason='Neither plate has an L label. f8r.13 is a Pt without a leaf leader and is too far from either leaf blade.')
answer=json.dumps(out,indent=2,ensure_ascii=False)+'\n'
if '--record' in sys.argv:(D/'result.json').write_text(answer)
else:assert answer==(D/'result.json').read_text()
print(out['result'])
