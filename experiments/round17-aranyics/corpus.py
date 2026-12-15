"""Read only the printed RVM and the cited biblical books. No glossary inference."""
import re,unicodedata as ud,json,sys,collections,xml.etree.ElementTree as ET
from pathlib import Path
import fetch
def grids(doc):
    body=doc.split('- VULGATE-INDEX GRID',1)[1].split('DECODING RULE',1)[0]
    books={'Matthew':'MAT','Malachi':'MAL','Psalms':'PSA','Ieremias':'JER','Rev.':'REV'}
    rows=[]
    for ch,code,book,c,v,target in re.findall(r'(?:(\d+)-)?([A-Z]{1,2})\s*\|\s*(Matthew|Malachi|Psalms|Ieremias|Rev\.)\s*(\d+):(\d+)\s*\|\s*([A-Za-z]+)\s*\|',body):
        if ch:assert c==ch
        rows.append((books[book],int(c),int(v),code,target.lower()))
    assert len(rows)==18,rows
    assert 'DI\n-> Index 9-D [Mt 9:5]: Dicere' in doc and 'IE/SA -> Index 1-I/S [Mt 1:1/Mt 1:18]: Iesu/Sancto' in doc
    rows+=[('MAT',9,5,'DI','dicere'),('MAT',1,1,'IE','iesu'),('MAT',1,18,'SA','sancto')]
    return rows
def keytable(doc):
    sections=[doc.split('DECODING TABLE v2.0',1)[1].split('DECODING RULE:',1)[0],
              doc.split('SINGLE INDEX MAPPING',1)[1].split('RULE: Use single',1)[0]]
    mapping={}
    for part,n in zip(sections,(2,1)):
        rows=re.findall(r'(?:^|[-\n])([A-Z]{1,2})\s*\|\s*([A-Z /]+?)\s*\|',part)
        assert len(rows)=={1:19,2:22}[n],rows
        for k,v in rows:
            assert len(k)==n
            mapping[k.lower()]=tuple(x.strip().lower() for x in v.split('/'))
    assert len(mapping)==41
    return mapping
def verse_append(res,k,text):
    assert k not in res,k
    res[k]=re.findall('[^\\W\\d_]+',text.lower(),re.UNICODE)
def latin(p):
    res={}
    for book,s in fetch.usfm(p/'latin').items():
        s=re.sub(r'\\f\s.*?\\f\*','',s,flags=re.S)
        assert '\\f' not in s
        s=re.sub(r'\\(?:q1|p|it)\*? *',' ',s)
        for mt in re.finditer(r'\\c (\d+)\s*(.*?)(?=\\c \d+|\Z)',s,re.S):
            c=int(mt[1])
            for mv in re.finditer(r'\\v (\d+)\s*(.*?)(?=\\v \d+|\Z)',mt[2],re.S):
                assert '\\' not in mv[2],(book,c,mv[1])
                verse_append(res,(book,c,int(mv[1])),mv[2])
    return res
def vul(p):
    res={}
    for b in ET.parse(p/'xml').getroot().findall('book'):
        tag=b.get('id').strip()
        if tag not in fetch.BOOKS:continue
        chapter=None
        for el in b:
            if el.tag=='c':chapter=int(el.get('id'))
            if el.tag=='v':
                verse_append(res,(tag,chapter,int(el.get('id'))),el.tail or '')
    return res
def fold(s):
    t=ud.normalize('NFD',s.lower().replace('æ','ae').replace('œ','oe').replace('j','i').replace('v','u'))
    return ''.join(a for a in t if not ud.combining(a))
def evaluate(rows,src,key):
    records=[]
    for i,(b,c,v,code,word) in enumerate(rows,1):
        vv=src.get((b,c,v),[])
        chapter=[x for id,s in src.items() if id[:2]==(b,c) for x in s]
        assert chapter
        r={'id':i,'book':b,'chapter':c,'verse':v,'code':code,'target':word,'target_printed_as_given':word in key[code.lower()],'n_verse':len(vv),'n_chapter':len(chapter)}
        for mode,fn in [('literal',lambda x:x.lower()),('folded',fold)]:
            w=list(map(fn,chapter));t=fn(word);u=list(map(fn,vv))
            d={'verse':t in u,'chapter':t in w,'first':{},'code':{}}
            for which,prefix in [('first',t[:1]),('code',fn(code))]:
                a=[x for x in w if x.startswith(prefix)]
                d[which]={'types':len(set(a)),'occurrences':len(a),'contains_target':t in a}
                if code=='AR' and which=='code':
                    d[which]['type_list']=sorted(set(a))
            if not d['verse']:d['matched_verses_same_chapter']=[k[2] for k,s in src.items() if k[:2]==(b,c) and t in map(fn,s)]
            r[mode]=d
        records.append(r)
    return records
def summary(rows):
    out={}
    for norm in ['literal','folded']:
        d=[x[norm] for x in rows]
        out[norm]={'verse_matches':sum(x['verse'] for x in d),'chapter_matches':sum(x['chapter'] for x in d)}
        for kind in ['first','code']:
            a=[x[kind]['types'] for x in d]
            out[norm][kind]={'over3':sum(n>3 for n in a),'two_or_three':sum(n in [2,3] for n in a),'unique_and_correct':sum(x[kind]['types']==1 and x[kind]['contains_target'] for x in d),'max':max(a),'median':sorted(a)[len(a)//2]}
    return out
def positions(verses):
    vv=[l for k,l in verses.items() if k[0]=='MAT']
    assert len(vv)>1000
    r=collections.Counter()
    for l in vv:
        for i,x in enumerate(l):
            if x=='amen':r['first' if i==0 else 'last' if i+1==len(l) else 'internal']+=1
    return dict(r)
def main(p):
    fetch.run(p)
    doc=fetch.article(p/'a1')
    assert doc==fetch.article(p/'a2')
    grid=grids(doc);key=keytable(doc);result={}
    for name,fn in [('eBible',latin),('VulSearch',vul)]:
        verses=fn(p); rows=evaluate(grid,verses,key)
        s=summary(rows)
        result[name]={'witness_verses':dict(collections.Counter(k[0] for k in verses)),'Matthew_Amen':positions(verses),'records':rows,'summary':s,'primary18':summary(rows[:18])}
        print(name,result[name]['witness_verses'],result[name]['Matthew_Amen'])
        print(s)
        print('verse issues',[(r['id'],r['target'],r['folded']['matched_verses_same_chapter']) for r in rows if not r['folded']['verse']])
        print('grid/table spelling',[(r['id'],r['target'],key[r['code'].lower()]) for r in rows if not r['target_printed_as_given']])
        print('AR',rows[7]['literal']['code'])
    (fetch.HERE/'bible.json').write_text(json.dumps(result,indent=2,ensure_ascii=False,sort_keys=True)+'\n')
if __name__=='__main__':main(Path(sys.argv[1]))
