from fetch import *
import html
index=(D/'Bindex.html').read_text()
r=re.findall(r'>(\d+)v:&nbsp;</a>([^<]+)',index)
a={int(i):html.unescape(s).strip() for i,s in r if int(i)<=35}
m={}
for n in range(1,31):
 s=(D/f'M{n}.html').read_text(encoding='latin1')
 nm=re.search(r'400px;">Bath, Pozzuoli, (.+?)\s*--',s)[1]
 m[n]=nm
# External chapter pairing from published subject labels, not plate similarity.
# Unnumbered in B-index: M27 Fons Episcopi, A31 explicitly numbered in Pellegrin catalogue. 
# M18 is provisionally matched to Silvia, M25 to Petroleo; these are less secure.
ma={i:i for i in range(1,14)}
ma.update({14:15,15:14,16:16,17:18,18:19,19:26,20:20,21:24,22:17,23:21,24:22,25:27,26:23,27:31,28:30,29:25,30:28})
assert len(set(ma.values()))==30
out=[dict(M=i,M_folio=f'{i+1}r',catalog=m[i],A=j,Bodmer_index=a.get(j,'Fons Episcopi: Pellegrin catalogue'),uncertain=i in [18,25]) for i,j in ma.items()]
Path('topics.json').write_text(json.dumps(out,indent=2))
for r in out:print(r['M'],r['catalog'],r['A'],r['Bodmer_index'])
