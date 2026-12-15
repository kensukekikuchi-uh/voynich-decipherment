import os,fitz,unicodedata,re,collections
from fir import decode
def berg():
 d=fitz.open(os.environ.get('SANTIAGO','..')+'/berg.pdf')
 for page in range(13,37):
    spans=[sp for b in d[page-1].get_text('dict')['blocks'] for l in b.get('lines',[]) for sp in l['spans'] if sp["font"].startswith("DejaVuSerifCondensed") and sp['size']>=8.5]
    rows=[]
    for sp in spans:
        x,y=sp['origin'];s=sp['text']
        right=sp['bbox'][2]
        if rows and abs(y-rows[-1][0])<2:
            gap=x-rows[-1][2]
            rows[-1][1]+= (' ' if gap>1.6 else '')+s
            rows[-1][2]=right
        else: rows.append([y,s,right])
    use=page!=13
    for y,s,right in rows:
        if '|1|' in s: use=True
        if use:yield page,round(y,1),s
def firs():
 for page in range(69,141):
    for y,size,s in decode(page):
        if s=='.' or y>=775 or size<10.25 or re.match(r'^II(?:\.|\s)',s):continue
        yield page,y,s
def terms(s):
 s=unicodedata.normalize('NFKC',s.lower()).replace('\u00ad','')
 s=re.sub(r'\|[^|]*\|',' | ',s)
 s=s.replace('(','').replace(')','')
 s=re.sub(r'[\[\]<>]',' | ',s)
 s=re.sub(r"([a-z])[-‐]\s*$",r"\1x-",s)
 # protect isolated weight abbreviations ending in dots 
 s=re.sub(r"(?<![a-z])(dr|sc|scr|on|lib|oz|lb|onc|dram|℥|℈|ℨ)\.",r" \1zx ",s)
 return re.findall(r"[a-zàèìòùéâîûç]+|[|.:;/!?*\[\]0-9]+",s)
def series(fn):
 return [(str((p,y,j)),[(w,w) for w in terms(s)]) for j,(p,y,s) in enumerate(fn())]
if __name__=='__main__':
 import json
 from score import evaluate,summarize,CLAIMS,SPECIFIC,sha
 F=series(firs);B=series(berg)
 print('F',len(F),len(dict(F)),'B',len(B),len(dict(B)))
 assert len(F)==len(dict(F)) and len(B)==len(dict(B))
 out={'logical_source':{'F':sha(str(F)),'B':sha(str(B))}}
 for i,G in enumerate((CLAIMS,SPECIFIC)):
  a=evaluate(B,F,G,seed=24752243+i)
  print(G,summarize(a))
  out['Bergamo_'+'_'.join(G)]=a
 with open('positive.json','w')as f:json.dump(out,f,indent=2,sort_keys=True)

