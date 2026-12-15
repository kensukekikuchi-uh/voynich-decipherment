from fetch import *
base='https://commons.wikimedia.org/wiki/Category:Balneis_Puteoli_-_BHVU_Valencia_Ms838'
get(('A.html',base,base))
def roman(i):return 'X'*(i//10)+['','I','II','III','IV','V','VI','VII','VIII','IX'][i%10]
a=(D/'A.html').read_text()
links={r[1]:r[0] for r in re.findall(r'href="/wiki/File:(Nomina_et_virtutes_[^/"]*?Villanova(?:_([XIV]+))?\.jpg)"',a)}
rows=[]
for i in range(1,36):
 name=links[roman(i) if i>1 else '']
 m=h.md5(name.encode()).hexdigest()
 img=f'https://upload.wikimedia.org/wikipedia/commons/{m[0]}/{m[:2]}/{name}'
 k=f'A{i:02d}.jpg'
 if not (D/k).exists():
  k=f'A{i:02d}prev.jpg'
  img=f'https://thumb.wikimedia.org/wikipedia/commons/thumb/{m[0]}/{m[:2]}/{name}/500px-{name}'
 rows.append((k,img,'https://commons.wikimedia.org/wiki/File:'+name))
run(rows,'AP')
