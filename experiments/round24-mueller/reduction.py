"""Post-control: the RF unrestricted example relies on extended glyphs.
Use the catalogue's published RF1b-er reduction to make those readings explicit."""
from study import *
def main():
 out={}
 iv.files['RFred']=('calendar/RF1b-er.txt','eb857a1f353b18983fbc25b954e1bbce227a26d99cefabfda9206ff9b57644d2')
 for mode in ['split','join','envelope']:
  G=all_words('RFred',mode,False)
  scopes={}
  for f in ['f78r','bath']:
   L=criteria(G,f)
   if mode!='envelope':scopes[f]={'counts':counts(repeat(L))}
   else:scopes[f]={'unknown':assignment(L,True)}
  if mode!='envelope':scopes['rank']=rank(G['all'])
  out[mode]=scopes
 examples=assignment(criteria(all_words('RF','envelope',False),'f78r'),True)['witness']
 plain=iv.sample('RFred');spelled=iv.sample('RF')
 # Different files may split adjoining words. Record the nearby loci, not
 # an arbitrary 1:1 indexing of words after comma fusion.
 out['loci']=[dict(locus=k,unknown=z,extended=spelled[k.split('.')[0]][k],reduced=plain[k.split('.')[0]][k])for k,i,z in examples if '?'in z]
 print(json.dumps({'path':iv.files['RFred'],'observations':out},indent=1))
if __name__=='__main__':main()
