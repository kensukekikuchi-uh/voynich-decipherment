"""Arithmetic of two manual witnesses; no OCR, downloads, or image output."""
import hashlib, json, sys
from pathlib import Path
assert __debug__
PDF_DIGEST='0db0144b89b2c9c01563efef0979b39137666dd933117c06563d508de661f53b'
def adjusted(gaps,title,front,pair,terminal):
 q=list(gaps)
 q[0]+=title-front
 q[1]-=pair
 q[-1]-=terminal
 assert min(q)>=0
 return q
def audit(raw):
 assert hashlib.sha256(raw).hexdigest()=='95b931bc419e38e231da2682b1801f86b6f917570e6bb0b9f36fa81bba2afded'
 a,b,(j,s)=map(json.loads,raw.splitlines())
 assert a[2:6]==b[2:6] and [a[-1],b[-1]]==[1,3]
 assert len(set(a[:2]+b[:2]))==4 and all(len(x)==64 for x in a[:2]+b[:2])
 # Handwritten observations: two readings of one scan, not two exemplars.
 for _,_,bands,counters,gaps,extras,_ in [a,b]:
  title,*body=bands
  total,n,ng,cross,black=counters
  front,pair,paren,gate,ingate,late,last,more=extras
  assert [sum(body[i:k]) for i,k in [(0,3),(3,6),(6,11),(11,13)]]==[27,12,23,20]
  assert total==sum(body)==sum(gaps)+n==82 and len(gaps)==n+1==9
  assert ng==cross==black==paren==ingate==more==0
  assert title==3 and front==body[0] and last==body[-1] and gate==6
  assert sum(adjusted(gaps,title,0,0,0))+n==85
  june=adjusted(gaps,title,front,0,late+last)
  sept=adjusted(gaps,title,front,pair,late+last)
  assert sum(june)+n==74 and sum(sept)+n==72
  assert [q*5 for q in june]==j and sept==s
 assert adjusted([2,4,8],1,1,2,3)==[2,2,5]
def main():
 audit(Path(__file__).with_name('expected.jsonl').read_bytes())
 if sys.argv[1:]==['--aggregates']:
  print('Two readings, layer arithmetic, and nine-gap projections checked.');return
 assert len(sys.argv)==2, 'supply --aggregates or the authorized local PDF'
 data=Path(sys.argv[1]).read_bytes()
 assert len(data)==16444076 and hashlib.sha256(data).hexdigest()==PDF_DIGEST
 import fitz
 with fitz.open(stream=data,filetype='pdf')as doc:
  assert len(doc)==44
 print('PDF identity and arithmetic checked. Inspect the printing manually.')
if __name__=='__main__':main()
