"""R45. Fixed chapter lexical check; no dose, instruction or treatment transcription."""
from patterns import *
import copy
from lxml import etree as E
import unicodedata as ud
def norm(s):return ''.join(c for c in ud.normalize('NFD',s.casefold())if ud.category(c)!='Mn')
x=E.parse(C/'45Dio.xml',E.XMLParser(no_network=True,resolve_entities=False))
ch=x.xpath('//*[@subtype="book" and @n="3"]/*[@subtype="chapter"]')
h={n.get('n'):n for n in ch}

def gres(k,v):
 b=copy.deepcopy(v)
 notes=[''.join(n.itertext())for n in b.findall('.//{*}note')]
 E.strip_elements(b,'{*}note','{*}lb','{*}pb','{*}milestone',with_tail=False)
 lines=[' '.join(''.join(q.itertext()).split()) for q in b.findall('.//{*}p')]
 assert lines
 def forms(a):return [w for s in a for w in re.findall(r'\w+',s)if re.search(r'δραχμ|δραγμ',norm(w))]
 tags=['οβολ','κοτυλ','κυαθ','μνα','ουγγ','λιτρ','ξέστ']
 z=dict(paragraphs=len(lines),body_sha256=sha('\n'.join(lines).encode()),count=len(forms(lines)),note_count=len(forms(notes)))
 if k in ('136','140','143','147','150'):
  z.update(heading=lines[0].split()[1],forms=forms(lines),other_stem_flags={t:sum(norm(s).count(norm(t))for s in lines)for t in tags})
 return z
H={k:gres(k,v)for k,v in h.items()}
assert '160' not in H
ix=[int(k)for k,v in H.items()if k.isdigit() and v['count']]
def nearest(n):
 before=max([i for i in ix if i<n],default=None);after=min([i for i in ix if i>n],default=None)
 return dict(before=before,after=after,nearest=min([i for i in ix if i!=n],key=lambda i:(abs(i-n),i)))
import subprocess as sp
raw=sp.check_output(['pdftotext','-layout','-f','548','-l','570',str(C/'45English.pdf'),'-']).decode()
eng={int(i):u for i,u in zip(*[iter(re.split(r'(?m)^[ \t]*3-(\d{3})\.',raw)[1:])]*2)}

def enres(i):
 u=re.sub('-[ \t]*\n[ \t]*','',eng[i].strip().lower())
 # Whole words to avoid 'compound' and the verb 'pounded'. Keep line-wrapped variants.
 def hits(rx):return re.findall(r'\b(?:'+rx+r')s?\b',u)
 return dict(first=eng[i].strip().split()[0],unit=hits('drachm(?:a|ae)?|dracm(?:a)?|dram(?:a)?'),
      stems=re.findall(r'\b(?:drachm|dracm|dram)\w*\b',u),
      auxiliary=hits('obol|ounce|cyath(?:us|i)?|cotyl(?:a|e)?|sextar(?:ius|ii)?|handful|pound'),
      exploratory=hits('teaspoon(?:ful)?'))
Ew={i:enres(i) for i in range(140,171)}
# Print folio records are manual observations, not serialized OCR.
print_obs={'Wellmann1906':{
 '136':dict(pp=[144,145],PDF=[172,173],unit='δραχμῶν',line='p145 l7'),
 '140':dict(pp=[149,150],PDF=[177,178],unit=None),
 '143':dict(pp=[152,153],PDF=[180,181],unit=None),
 '147':dict(pp=[156],PDF=[184],unit=None,note='print final vowel followed by dot; TEI has extra final sigma'),
 '150':dict(pp=[158,159],PDF=[186,187],unit='δραχμῆς',line='p158 l10')},
 'Laguna1555':{
 '147':dict(pp=[360],PDF=[375],title='Anthylide',unit='dramas'),
 '151':dict(pp=[364],PDF=[379],title='Peonia',unit=None),
 '154':dict(pp=[366,367],PDF=[381,382],title='Rubia',unit=None),
 '161':dict(pp=[369,370],PDF=[384,385],title='Anagyris',unit='drama')}}
raw={'Greek':H,'nearest':{a:nearest(a)for a in (140,143,147)},'English':Ew,
 'English_nearest_literal_candidates':[i for i,v in Ew.items()if v['unit']or v['stems']],
 'manual_not_OCR':print_obs}
print(raw['nearest'],raw['English_nearest_literal_candidates'])
for k in print_obs['Wellmann1906']:print(k,H[k])
print([(i,s['exploratory'])for i,s in Ew.items()if any(s[t]for t in ('exploratory','auxiliary','stems'))])
dump('comparators.json',raw)
