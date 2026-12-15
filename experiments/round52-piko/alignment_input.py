from common import *
def native_groups(t,split=True):
 return re.findall('[^.]+',t.replace(',','.' if split else ''))
def surface(t):
 return t if re.fullmatch('[a-z]+',t) else '?'
def apost(i,reverse,alphabet):
 a=[]
 for t in field(i):
  t=normalize(t)
  u=ids(t[::-1]if reverse else t,'R49')
  a.append(''.join(alphabet[x-1]if x>0 else (' 'if not x else '?') for x in u))
 return a
def native(f,ed='ZL',split=True,p0=False):
 return [(n,' '.join(map(surface,native_groups(s,split))))for n,k,s in page('f58'+f,ed)if not p0 or k=='P0']
if __name__=='__main__':
 p=C/'52distance.json'
 data=[{'A':apost(i,True,K['EVA']),'B':[t for n,t in native(f)]}for f,(i,j) in side.items()]
 p.write_text(dump(data))
 print(p,sha(p.read_bytes()))
