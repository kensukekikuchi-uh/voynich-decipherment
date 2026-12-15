"""Exhaustive same-panel label vs line-start comparison using normalized o-forms.
The only normalization is optional removal of a single q at the start before o.
"""
from pathlib import Path
from collections import defaultdict,Counter
import hashlib,os,json,re,math
D=Path(__file__).resolve().parent
ROOT=Path(os.environ.get('VM_ROOT',D.parent))
SRC={'ZL':('ZL3b-n.txt','bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc'),
     'IT':('structure/IT2a-n.txt','7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5'),
     'RF':('structure/RF1b-e.txt','e7d3238e35743e06c63367a933909ec37b1e2de7ada3a1b449447eafa1918782'),
     'VT':('structure/VT0e-n.txt','e13ba5e073cae54722bc095db8eb9a1aa9c7105f45a70f66a0aad236077f2426')}
def sha(b):return hashlib.sha256(b).hexdigest()
def put(data,p):return (D/p).write_text(json.dumps(data,indent=2,sort_keys=True)+'\n')
def pull(which):
    f,h=SRC[which];b=(ROOT/f).read_bytes();assert sha(b)==h
    lines={}
    for line in b.decode('latin1').splitlines():
        head=re.match('^<([^,.>]+)>',line)
        if head:
            props=dict(re.findall(r'\$(\w)=([^ >]+)',line));hand=props.get('H','?')
        z=re.search('<@H=(.)>',line)
        if z:hand=z[1]
        m=re.match(r'^<([^.>]+)\.(\d+),(.)(..)>\s*(.*)',line)
        if not m:continue
        page,no,sep,typ,raw=m.groups()
        if sep=='!':continue
        key=page,int(no)
        assert key not in lines
        text=re.sub('<[^>]*>','',raw.replace('<->','.').replace('<~>','?')).strip()
        vals=text.split('.')
        lines[key]=dict(typ=typ,sep=sep,hand=hand,start='<%>' in raw,vals=vals)
    return lines
def examples():
    tables={key:pull(key)for key in SRC}
    records=tables['ZL']; candidates=[];body=defaultdict(list);nr=Counter()
    for (p,i),r in records.items():
        islabel=r['typ'].startswith('L')
        if not islabel and r['typ']!='P0':continue
        if islabel:nr['all_L']+=1
        if islabel and len(r['vals'])!=1:continue
        w=r['vals'][0];t='label'if islabel else 'body'
        if islabel:nr['single_locus']+=1
        if not re.fullmatch('q?o[a-z]+',w):continue
        nr[t]+=1
        k=(p,r['hand'],w.removeprefix('q'))
        if islabel:candidates.append((k,i))
        else:body[k].append(i)
    def edition(p,i):
        return {tag:loc[p,i]['vals'][0]if(p,i)in loc else '?'for tag,loc in tables.items()}
    def row(p,i):
        s=records[p,i];readings=edition(p,i)
        return dict(no=i,kind=s['typ'],locator=s['sep'],paragraph_start=s['start'],versions=readings,unanimous=len(set(readings.values()))==1)
    results=[]
    for (p,h,w),i in candidates:
        m=body.get((p,h,w),[])
        if not m:continue
        label=row(p,i);others=[row(p,j)for j in m]
        results.append(dict(page=p,hand=h,base=w,label=label,body=others))
    nr['same_page_hand_photo_slot_base_labels']=len(results)
    nr['all_body_pairs']=sum(len(t['body'])for t in results)
    nr['four_agree_body_pairs']=sum(q['unanimous'] and t['label']['unanimous']for t in results for q in t['body'])
    nr['distinct_pages']=len({v['page']for v in results})
    return dict(counts=nr,matched=results)
if __name__=='__main__':
    data=examples();put(data,'candidates.json');print(data['counts'])
