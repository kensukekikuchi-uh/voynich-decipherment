"""Line-number and witness check: compare actual PDF text, supplement line IDs and V2's OCR."""
from common import *
import subprocess
z=zipfile.ZipFile(M/'m30kb2.zip')
data=z.read('references/medical_corpus/bhesajja_manjusa_reocr.txt')
raw=data.decode().split('\n')
def compact(s):return re.sub(r'[^a-z]','',s.lower())
def loc(n):
 line=raw[n-1]; pre='\n'.join(raw[:n-1])+('\n'if n>1 else'')
 return dict(LF=n,other_position=1+len(pre.splitlines())+int(line.startswith('\f')),
   FFpage=(pre+line).count('\f')+1,bytes_sha256=digest(line.encode()))
def verify_lines():
 assert raw[0].startswith('=== VOLUME 1')and '1973' in raw[0]and 'Liyanaratne' in raw[0]
 assert raw[16].strip()=='ProQuest Number: 10672895'
 assert 'beneragama'in compact(raw[63])and '1952'in re.sub(r'\D','',raw[65])
 assert 'examinesomeofthemedicalworks'in compact(raw[21813])
 assert compact(raw[22736])=='varayogasaraya'
 assert 'fortyeightcikitsasorchapters'in compact(raw[22749])
 assert re.sub(r'\D','',raw[22793])=='6612108'
 assert raw[27871].startswith('=== VOLUME 2')
 return dict(ocr_sha=digest(data),LF_count=data.count(b'\n'),FF_count=data.count(b'\f'),primary_lock=[22745,22820],
  exact_title_line=22737,work_names_or_partial_anchors=[22778,22779,22780,22803,22826,22863,22867],
  sarvaroga=[n for n,s in enumerate(raw,1)if 'sarvaroga'in compact(s)],
  selected=[loc(n)for n in [1,17,42,64,66,21814,22589,22737,22745,22750,22778,22779,22780,22794,22803,22820,22826,22863,22867,22873,27872,28118,28124,28147,28148,28217,28221,28232,28254,28255,41656]])
def chapter_lines():
 av=[list(map(int,s.split()))for s in Path('toc.tsv').read_text().splitlines()if s and not s.startswith('#')]
 assert [s[0]for s in av]==list(range(19,61))
 for nr,n,pg in av:
  x=raw[n-1].replace('S','5').replace('5 I','51')
  assert x.startswith(str(nr)+' '),(nr,n,x)
 actual={n:nr for nr,n,pg in av}
 A=zipfile.ZipFile(M/'m30supp6.zip').read('supplementary/RECIPE_FULL_BM_PARALLEL.md').decode().splitlines()
 rows=[];dups=defaultdict(list)
 for n in range(29,72):
  col=A[n-1].split('|');nr=int(col[1]); assert nr==n-11
  for addr in map(int,re.findall(r'L(\d+)',col[4])):
   if not 28118<=addr<=28268:continue
   dups[addr].append(nr)
   r=dict(citation_line=n,claimed_chapter=nr,claimed_LF=addr,actual_number=actual.get(addr),line_sha=digest(raw[addr-1].encode()))
   r['role']='correct'if actual.get(addr)==nr else ('different_chapter' if addr in actual else ('other_nonempty'if raw[addr-1].strip()else 'empty'))
   rows.append(r)
 return dict(scope='V6 §1 table supplement lines 29–71 pointers into V2 volume-2 contents block LF28118:28268 only; other citations outside scope',counts=Counter(s['role']for s in rows),duplicate={str(k):s for k,s in dups.items()if len(s)>1},rows=rows)
def compare_pdf():
 fragment=data.split(b'=== VOLUME 2')[1].split(b'===',1)[1].removeprefix(b'\n\n')
 pasted=subprocess.check_output(['pdftotext',M/'m30bm.pdf','-'],stderr=subprocess.DEVNULL)
 u,v=fragment.split(b'\f'),pasted.split(b'\f')
 assert len(u)==len(v)==315 and u[-1]==v[-1]==b''
 u=u[:-1];v=v[:-1]
 drop=lambda s:b''.join(s.split())
 assert u[7:9]==v[7:9]
 return dict(embedded_pages=len(u),exact_pages=sum(s==t for s,t in zip(u,v)),after_whitespace=sum(drop(s)==drop(t)for s,t in zip(u,v)),still_different=[i for i,(s,t)in enumerate(zip(u,v),1)if drop(s)!=drop(t)],toc_pdf_pages={str(k):digest(u[k-1])for k in [8,9]},relevance='The published contents text is in the released OCR verbatim; no claim of same binary PDF or authority of OCR readings.')
if __name__=='__main__':
 materialize({'core':M,'visual':M})
 dump(dict(pointers=chapter_lines(),provenance=verify_lines(),pdf=compare_pdf()))

