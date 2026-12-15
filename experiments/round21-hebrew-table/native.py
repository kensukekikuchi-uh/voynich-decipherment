"""Strict, alternate, and fully space-blind tests of limited source spellings, no glyph substitutions."""
from inverse import *
def rows(tag):
 name=next(n for n in S if n.startswith(tag) and n.endswith('.txt'))
 path=next((p/name for p in (D,H.parent,H.parent/'structure') if (p/name).exists()),None)
 if path is None:path=obtain(name)
 assert digest(path.read_bytes())==S[name]['sha256']
 for line in path.read_text('latin1').splitlines():
  m=re.fullmatch(r'<(f[^,>]+),.([A-Z][a-z0-9])>\s*(.*)',line.strip())
  if not m:continue
  pos,typ,raw=m.groups()
  clean=re.sub(r'<(?:![^>]*|[%$])>','',raw)
  clean=re.sub(r'<[-~]>','.',clean)
  clean=re.sub(r'\[[^\]]*\]|@\d+;','?',clean)
  clean=re.sub(r'[{} ]','',clean)
  clean=re.sub(r'[^a-z.,]','?',clean)
  yield pos,typ,clean
A=['f33v','f68r2','f79v','f84v','f85r','f88r','f104v','f108v','f112']
def listed(L):
 a=L.split('.')[0]
 return next((f for f in A if a==f or f=='f112'and a in ['f112r','f112v'] or f=='f85r'and a in ['f85r1','f85r2']),None)
def joined(t):return t.replace(',','').replace('.','')
def one(tag):
 data=list(rows(tag))
 hits=[];other=[];contact=[];qdr={};kinds={'strict':r'(?<![^.])oram(?![^.])','split':r'(?<![^.,])oram(?![^.,])','join':r'(?<![^.])oram(?![^.])','any':r'oram'}
 for pos,typ,t in data:
  z=joined(t)
  if 'oram' in z:
   ids={name:len(re.findall(pattern,value)) for (name,pattern),value in zip(kinds.items(),[t,t,t.replace(',',''),z])}
   p=z.find('oram');near=z[max(0,p-8):p]
   hits.append({'loc':pos,'typ':typ,'WB':listed(pos),'prev8':near,'q_before_occ':bool(re.search('qd[a]*oram',z)),'n':ids})
  if 'okolchy' in z:other.append([pos,typ,bool(re.search(r'(?<![^.])okolchy(?![^.])',t))])
  if pos in ['f84v.2','f84v.1','f68r2.2','f88r.13']:
   contact.append([pos,t if not pos.startswith('f68') else t.split('.')[-2:]])
 for mode,strings in [('same_row',[joined(t) for l,c,t in data]),('all_rows_no_spaces',[''.join(joined(t)for l,c,t in data)]),('same_row_no_oa',[re.sub('[oa]','',joined(t))for l,c,t in data]),('all_rows_no_oa',[re.sub('[oa]','',''.join(joined(t)for l,c,t in data))])]:
  qdr[mode]={w:sum(a.count(w)for a in strings)for w in ['q','qd','qdrm','qdirm']}
 report={k:{'WB_hits':sum(r['n'][k]for r in hits if r['WB']),'all':sum(r['n'][k] for r in hits),'WB_missing':{a:(2 if a=='f112' else 1)-sum(r['n'][k]for r in hits if r['WB']==a)for a in A if (2 if a=='f112'else 1)!=sum(r['n'][k]for r in hits if r['WB']==a)}}for k in kinds}
 return {'edition':tag,'transcription_rows':len(data),'oram':report,'key_related':qdr,'per_oram':hits,'per_okolchy':other,'illustrative':contact}
def platecompare():
 G=load('visual.json')['isolated']
 # physical slot in the text, not a substitution for the heldout glyph
 coords=[(3,3),(4,3),(2,2),(3,4),(5,1),(2,4),(1,1),(4,2),(5,4)]
 calls=G['ratings'].translate(str.maketrans('AB','tk'))
 out={'observed':calls}
 for tag in ['ZL','IT','VT','RF']:
  d=dict((l,t)for l,c,t in rows(tag))
  glyphs=[]
  for i,n in coords:
   raw=d['f84v.'+str(i)].split('.')[n-1]
   glyphs.append(re.search('[kt]',raw)[0])
  out[tag]={'letters':''.join(glyphs),'ok':sum(p==q for p,q in zip(calls,glyphs))}
 return out
def verify():
 assert inv('בר המג')=='qdrm' and inv('בר הימג')=='qdirm'
 assert inv('בר')=='qd' and not reachable('בר')
 assert not reachable('המג') and reachable('ברהמג')
 assert {a for a in K if any('ב'in v for v in K[a])}=={'q'}
 assert inv('האמעג')=='oram'
 # a leading optional HE is not discarded in forward scoring
 assert dist('qdoram','ברההמג')>0
 assert all(dist('oram',s)>0 for s in ['המג','הימג','בר המג','בר הימג'])
 assert dist('okeeey','האחכך כו',ignore=True)==1 and dist('oteeey','האחכך כו',ignore=True)==0
 assert dist('okolchy','האלהאשתהו')==0
def paper():
 t=[]
 for n,f,x,h in pairdoc():
  if 'oram' in x.split() or 'האמעג' in h.split():
   t.append({'loc':n,'source_word':x.split().index('oram')+1,'output_word':h.split().index('האמעג')+1,'source_prev':x.split()[x.split().index('oram')-1],'output_prev':h.split()[h.split().index('האמעג')-1]})
 return t
if __name__=='__main__':
 verify()
 o={'paper_oram':paper(),'plate':platecompare(),'editions':{tag:one(tag)for tag in ['ZL','IT','RF','VT']}}
 save('native.json',o)
 print(o['paper_oram'],o['plate'])
 for tag,q in o['editions'].items():
  print(tag,q['oram'],q['key_related']['same_row'],q['key_related']['same_row_no_oa'],[l for l in q['per_okolchy']])
