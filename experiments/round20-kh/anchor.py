"""Bounded mechanical check of the K.H. ez anchor. Not a test of the Basque language per se."""
from khdata import *
from collections import Counter
from functools import lru_cache
from html import unescape
import json
EX={
 'EtxepareBPrimitiae.pdf':('https://klasikoak.armiarma.eus/pdf/EtxepareBPrimitiae.pdf','0ebb016c1f8c57785d74acb7c1cd67a47848efa8eeffae74b8260245be7090cf'),
 'LeizarragaTesta004.htm':('https://klasikoak.armiarma.eus/idazlanak/L/LeizarragaTesta004.htm','a7d4e4a1f723ce0767a2cbb5e9911bbc6205ea088cf693dde577436b06ba0241')}
def reference(root):
    b=fitz.open(root/'EtxepareBPrimitiae.pdf')
    assert len(b)==35
    for n in range(3,35):
        for r,s in enumerate(txt(b,n).splitlines(),1):
            if n==3 and s.startswith('Erregeren'):break # preceding prose occupies the left half of this opening
            if s.strip() and s.strip() not in ('LINGUAE VASCONUM PRIMITIAE','Bernard Etxepare') and not s.strip().isdigit():
                yield 'p%d.l%d'%(n,r),words(s)
def independent(root):
    h=(root/'LeizarragaTesta004.htm').read_bytes().decode('latin1')
    a=re.findall(r'<FONT SIZE=2>(?:&nbsp;\s*){4}(\d+)\s+(.*?)</FONT>',h,re.S)
    assert len(a)==1072
    for k,(v,s) in enumerate(a,1):
        line=unescape(re.sub(r'<[^>]*>','',s))
        yield 'item%d.v%s'%(k,v),words(line)
def words(s):
    # Tokenization: preserve inner punctuation/hyphens except punctuation touching a word edge.
    # Insert a hard barrier at clause marks and unparseable strings.
    a=[]
    for t in unicodedata.normalize('NFC',s).casefold().split():
        w=t.strip('“”"\'«»().,;:¡!¿?‘’—–[]')
        if w:a.append(w if w.isalpha() else '?')
        if any(a in t for a in ',;?.!:'):a.append('|')
    return a
@lru_cache(None)
def allinv(s):
    if not s:return ['']
    return [g+x for g,b in chart.items() if s.startswith(b) for x in allinv(s[len(b):])]
def legit(s):
    return [x for x in allinv(s) if decode(x,chart)==s]
def outside(root,code):
    for line in (root/(code+'-n.txt')).read_text('latin1').splitlines():
        m=re.fullmatch(r'<(f[^.,]+)\.(\d+),.P0>\s*(.+)',line)
        if m and m[1] not in ('f78r','f58r'):
            yield m[1]+'.'+m[2],[decode(w,chart) for w in split(m[3])]
def collect(lines):
    out=Counter();events=[];total=0
    for title,row in lines:
        total+=1
        for i,w in enumerate(row):
            if w=='|':continue
            out['all_forms']+=1
            if w=='ezezkoz':out['ezezkoz']+=1
            nxt=row[i+1] if i+1<len(row) and row[i+1]!='|' else None
            if w=='ez':
                out['ez']+=1
                if not nxt:continue
                out['free_with_successor']+=1
                w1=nxt;ty='apart'
            elif w.startswith('ez') and len(w)>2:
                out['longer_initial_ez']+=1
                w1=w[2:];ty='joined'
            else:continue
            if '?' in w1:out['indeterminate']+=1;continue
            if len(w1)>=2 and w1[0] in 'dt':
                out['candidates_'+ty]+=1
                events.append((title,i+1,ty,'ez'+w1))
    return dict(lines=total,**out),events
def assess(d,targets,swap=False):
    forms=targets | (set('ez'+('t' if t[2]=='d' else 'd')+t[3:] for t in targets) if swap else set())
    summaries={}
    for label,ls in d.items():
        summary,events=collect(ls)
        kept=[r for r in events if r[-1] in forms]
        src={t:[x[:3] for x in kept if x[-1]==t] for t in sorted(forms)}
        sub={t:[(k,m.start()+1) for k,w in ls for m in re.finditer('(?='+re.escape(t)+')',''.join(w))] for t in sorted(forms)}
        summaries[label]={'summary':summary,'exact':len(kept),'per_form':src,'unspaced_substrings':sub,
                          'n_substrings':sum(map(len,sub.values()))}
    return summaries
def main(root):
    PINS.update(EX);get(root,'--download' in sys.argv)
    reference_rows=list(reference(root))
    _,events=collect(reference_rows)
    counts=Counter(r[-1] for r in events)
    targets={z for z,c in counts.items() if c>=2 and legit(z)}
    print('Eligible training counts and inverse',[(z,counts[z],legit(z)) for z in sorted(targets)])
    d={'E':reference_rows,'L':list(independent(root))}
    art=article(root)
    for f in ('f78r','f58r'):
        d['KH_'+f]=[(f+'.author'+str(i),r) for i,r in enumerate(art[f],1)]
        for code in codes:
            d[code+'_'+f]=[(f+'.'+str(n),[decode(w,chart) for w in split(r)]) for n,r in rows(root,f,code)]
    for code in codes:d[code+'_otherP0']=list(outside(root,code))
    strict=assess(d,targets);sensitive=assess(d,targets,True)
    results={'inverses':{w:legit(w) for w in sorted(targets)},'primary':strict,'dt_both':sensitive}
    for label,x in strict.items():
        print(label,*(x['summary'].get(k,0) for k in ('lines','free_with_successor','longer_initial_ez','indeterminate','candidates_apart','candidates_joined','ezezkoz')),x['exact'],sensitive[label]['exact'],x['n_substrings'],sensitive[label]['n_substrings'])
    Path('anchor.json').write_text(json.dumps(results,ensure_ascii=False,indent=1,sort_keys=True)+'\n')
if __name__=='__main__':main(Path(sys.argv[1]))
