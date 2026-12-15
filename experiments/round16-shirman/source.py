"""Finite source identity audit for the public Shir-man demonstration, no reading assumptions."""
from pathlib import Path
from collections import defaultdict,Counter
from html import unescape
from functools import lru_cache
import sys, re, json, fetch

def table(doc, header):
    block=doc[doc.index(header):].split('</table>',1)[0]
    lines=[]
    for row in re.findall(r'<tr[^>]*>(.*?)</tr>',block,re.S):
        cells=[unescape(re.sub(r'<[^>]+>','',x).strip()) for x in re.findall(r'<td[^>]*>(.*?)</td>',row,re.S)]
        if cells: lines.append(cells)
    return lines

def examples(doc):
    codes=re.findall(r'<pre><code>Original.*?</code></pre>',doc,re.S)
    assert len(codes)==3
    res=[]
    for code in codes:
        raw=code.split('\n')[0].split(':',1)[1].strip()
        latin=re.search(r'(?:Latin \(expanded\)|Selected Reading): *([a-zA-Z ]+)',code)[1].strip().lower()
        assert len(raw.split())==len(latin.split())
        res.append((raw,latin))
    return res

def project(doc):
    data=[]
    for sec,head,face,n in [('11','<h2>11.','f1r',31),('12.1','<h3>12.1','f1v',10),('12.2','<h3>12.2','f1v',15)]:
        t=table(doc,head)
        assert len(t)==n
        for i,r in enumerate(t,1):
            assert r[0]==str(i), (r[0],i)
            data.append((sec,i,face,r[1],r[2]))
    return data

def strict(s):
    s=re.sub(r'<[!%$][^>]*>','',s.strip())
    return re.sub(r'[.\s]+','.',s)

@lru_cache(None)
def variants(s):
    m=re.search(r'\[([^][]+)\]',s)
    if m and ':' in m[1]:
        values=set()
        for item in m[1].split(':'):
            values.update(variants(s[:m.start()]+item+s[m.end():]))
        return frozenset(values)
    return frozenset([re.sub(r'[.,{} !]','',s.replace('<->',''))])

def parse(fn,letter):
    res={}
    for line in fn.read_bytes().decode('latin1').splitlines():
        m=re.match(r'^<(f[^. >]+)\.([^,>]+),[^>;]+(?:;([A-Za-z0-9]))?>\s*(\S.*)',line)
        if not m or m[3]!=letter:continue
        k=m[1]+'.'+m[2]
        if k in res:raise ValueError((fn.name,k))
        res[k]=strict(m[4])
    assert res
    return res

def condense(ids, n=12):
    # Do not assign place from very short anchors. Count if contiguous and >=n.
    return len(min(ids,key=len))>=n and all(s.isascii() and s.isalpha() for s in ids)

def chain(rows):
    usable=[]
    for rec in rows:
        if rec['anchor']:
            for kid in rec['joined']:
                face,n=kid.split('.',1)
                if n.isdigit():
                    usable.append((rec['i'],face,int(n)))
    s=set(usable)
    runs=[]
    for a,f,x in sorted(s):
        if (a-1,f,x-1) in s:continue
        n=1
        while (a+n,f,x+n) in s:n+=1
        if n>=2:runs.append([a,f,x,n])
    return runs

def probe(doc,db):
    idx=defaultdict(set)
    for k,s in db.items():
        for v in variants(s):idx[v].add(k)
    details=defaultdict(list)
    for sec,i,face,eva,latin in project(doc):
        can=strict(eva)
        vz=variants(can)
        matches=sorted(set().union(*(idx[v] for v in vz)))
        details[sec].append(dict(i=i,anchor=condense(vz),exact_at_id=can==db.get(face+'.'+str(i)),joined=matches,
            joined_at_id=face+'.'+str(i) in matches,joined_on_face=any(k.startswith(face+'.') for k in matches)))
    samples=[]
    for sec,(raw,latin) in enumerate(examples(doc),1):
        want=raw.replace(' ','.')
        full=sorted(k for k,s in db.items() if s==want)
        substring=sorted(k for k,s in db.items() if '.'+want+'.' in '.'+s.replace('<->','.')+'.')
        joined=sorted(k for k,s in db.items() if any(want.replace('.','') in v for v in variants(s)))
        samples.append(dict(sec=sec,strict_line=full,token_group=substring,continuous=joined))
    result={}
    for sec,rows in details.items():
        t={key:sum(r[key] for r in rows) for key in ['exact_at_id','joined_at_id','joined_on_face','anchor']}
        t['same_serial_f2r']=sum(('f2r.'+str(r['i'])) in r['joined'] for r in rows)
        t['same_serial_f2r_anchor']=sum(('f2r.'+str(r['i'])) in r['joined'] and r['anchor'] for r in rows)
        t['matched_anywhere']=sum(bool(r['joined']) for r in rows)
        t['anchor_chains_start_i_face_line_length']=chain(rows)
        result[sec]=t
    return {'rows':len(db),'tables':result,'examples':samples,'observations':details}

def conjunction(doc):
    out={}
    for split in [False,True]:
        obs=[]
        for sec,i,face,eva,latin in project(doc):
            toks=[x for x in re.split('[. ,]+' if split else '[. ]+',eva.replace('<->','.')) if x]
            et=len(re.findall(r'\bet\b',latin.lower()))
            for j,t in enumerate(toks,1):
                if t=='daiin':
                    obs.append(dict(sec=sec,i=i,j=j,tokens=len(toks),before=2*j-1<len(toks),et_count=et))
        out['comma_split' if split else 'comma_not_split']={'occurrences':obs,'totals':dict(Counter(('early' if x['before'] else 'other')+('/et' if x['et_count'] else '/no') for x in obs))}
    return out

def main(src):
    fetch.run(src)
    doc=(src/'shir.html').read_text()
    result={'conjunction':conjunction(doc),'editions':{}}
    for file in sorted(src.glob('*.txt')):
        if file.name not in fetch.MANIFEST:continue
        for ch in ('H','F','U') if file.name.startswith('LSI') else [None]:
            data=parse(file,ch)
            ans=probe(doc,data)
            result['editions'][file.name+(':'+ch if ch else '')]=ans
    Path('source.json').write_text(json.dumps(result,ensure_ascii=False,indent=2,sort_keys=True)+'\n')
    for fname,a in result['editions'].items():
        print(fname,a['rows'],[(s,d['exact_at_id'],d['joined_at_id'],d['same_serial_f2r']) for s,d in a['tables'].items()],[(r['sec'],len(r['continuous'])) for r in a['examples']])
    print([d['totals'] for d in result['conjunction'].values()])
if __name__=='__main__':
    main(Path(sys.argv[1]))
