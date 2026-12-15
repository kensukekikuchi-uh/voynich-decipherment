"""Extract native-binding positions from the private font in public text.
No article images or English glosses in output.
"""
import hashlib,pathlib,sys, re,json,collections
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent.parent/'round13-hoffmann'))
from analyze import *
FULL='a049c3e318299e3bba03165b0ba076463de66d7a1f329f0d28c4465ef6d54cb1'
def claims(pages):
 assert hashlib.sha256('\f'.join(pages[1:]).encode()).hexdigest()==FULL
 re_face=re.compile(r'(?i)(?<!\w)f?(\d{1,3}[rv][1-3]?(?:-[lr])?)\b')
 re_font=re.compile(r'[\uf021-\uf0ff]+')
 no=r'(\d+)(?:st|nd|rd|th)'
 pos=re.compile(fr'(?:{no}\s+para(?:graph)?[,]?\s+)?{no}\s+line,?\s+{no}\s+word\b(\*)?',re.I)
 check=re.compile(fr'(?i)(?:{no}\s+words?\b|last word on page)')
 letters=collections.defaultdict(list)
 for n in range(140,231):
  line=pages[n]
  heads=list(re_face.finditer(line))
  for j,t in enumerate(heads):
   part=line[t.start():heads[j+1].start()if j+1<len(heads)else None]
   face='f'+t[1].lower()
   if not check.search(part):continue
   mark=re_font.search(part)
   assert mark,(n,face)
   code=''.join(chr(ord(c)-0xf000)for c in mark.group())
   mode="main"
   if face=='f41v' and n==160:
    assert '6th or 7th' in part
    a,b,c=None,None,1;mode='two possible lines';starred=False
   elif face=='f45r' and n==179:
    assert '1st para, 3rd line, 1st & 2nd words' in part
    a,b,c=1,3,1;mode='explicit two words';starred=False
   elif face=='f43r' and n==207:
    assert 'last word on page' in part
    a,b,c=None,-1,-1;mode='last word';starred=False
   else:
    fit=pos.search(part)
    assert fit,(n,face,repr(part[:150]))
    a,b,c=[int(x)if x else None for x in fit.groups()[:3]]
    starred=bool(fit[4])
   if any(x not in E for x in code):mode='special font or unknown glyph'
   if face=='f90v':mode='foldout not specified'
   if face=='f24v':mode='PUA apostrophe separated from code'
   letters[(face,a,b,c,code,mode)].append((n,starred))
 print('ordinal mentions',sum(len(check.findall(pages[n]))for n in range(140,231)),sum(map(len,letters.values())),'unique',len(letters),file=sys.stderr)
 assert sum(map(len,letters.values()))==sum(len(check.findall(pages[n]))for n in range(140,231))
 rows=[]
 for (face,a,b,c,code,mode),z in letters.items():
  rows.append({'sheets':[n for n,_ in z],'star':any(v for _,v in z),'face':face,'paragraph':a,'line':b,'word':c,'font':code,'EVA':eva(code)if set(code)<=E.keys()else None,'category':mode})
 return rows
if __name__=='__main__':
 print(json.dumps(claims(doc(sys.argv[1])),indent=1,ensure_ascii=False))

