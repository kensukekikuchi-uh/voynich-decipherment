from pathlib import Path
import collections,hashlib,json,re,sys
root=Path(sys.argv[1] if len(sys.argv)>1 else '/workspace/scratch/8b115cbb0687/voynich-decipherment')
out={}
for f in ('ZL3b-n.txt','calendar/IT2a-n.txt','calendar/RF1b-er.txt'):
 data=(root/f).read_bytes(); modes={}
 for policy in ('p0','p-all','all'):
  c=collections.Counter();codes=collections.Counter()
  for line in data.decode().splitlines():
   p=re.match(r'^<(f(\d+)([rv])\d*\.\d+),.([A-Za-z0-9]+)>\s+(.*)$',line)
   if not p:continue
   _,num,rv,code,body=p.groups()
   if num in ('57','68') and rv=='v':continue
   if (policy=='p0' and code!='P0') or (policy=='p-all' and not code.startswith('P')):continue
   body=re.sub(r'<-[^<>]*>','.',body);body=re.sub(r'<[^<>]*>','',body)
   for w in re.split(r'[.,\s]+',body):
    if not re.fullmatch('[a-z]+',w):continue
    codes[code]+=1
    for s in re.findall(r'ckh|cth|ch|sh|[a-z]',w):c[{'ckh':'k','cth':'t'}.get(s,s)]+=1
  ordered=sorted(c.items(),key=lambda i:(-i[1],i[0])); known=set('o a ch e y i n d r sh l k t q'.split())
  modes[policy]={'types':dict(sorted(codes.items())),'words':sum(codes.values()),'units':sum(c.values()),'counts':ordered,'reserved':[(i,k,n) for i,(k,n) in enumerate(ordered,1) if k not in known]}
 out[f]={'sha256':hashlib.sha256(data).hexdigest(),'results':modes}
print(json.dumps(out,indent=2,ensure_ascii=False))
