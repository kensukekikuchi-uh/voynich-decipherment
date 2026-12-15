"""Independent necessary check, published spelling test, and dictionary indexing."""
from common import *
from extend import eachmap,emit
from spaceless import text
from groups import broad
import unicodedata,fitz,re
def folded(s):
    return ''.join(c for c in unicodedata.normalize('NFD',s.casefold()) if unicodedata.category(c)!='Mn')
def lexical():
    with fitz.open(FILES['glossary'])as d:
        rec={key:[] for key in ['kal','leaf','leaves','foliage']}
        for i,p in enumerate(d,1):
            for j,line in enumerate(p.get_text().splitlines(),1):
                t=folded(line)
                for key in rec:
                    if re.search(r'\b'+key+r'\b',t):
                        rec[key].append((i,j,t.strip()==key))
        assert ('Nebel'in d[2].get_text() and 'Mike Brisco'in d[1].get_text())
        for pg,expected in [(21,'kal SWr Morph:'),(76,'kal SWr v.'),(78,'kal SWr Pl:'),(120,'lär Pl: lär.'),(120,'yär SWr SCa SEb'),(121,'yɔ̈r SWr SEb')]:
            assert expected in d[pg-1].get_text(),(pg,expected)
    # These coordinates index manual checks, NOT automatic recognition.
    scan={54:[38,80,317,306,441],112:[96,285,135,542,197],170:[155,281,236,526,276],171:[156,98,624,287,652]}
    with fitz.open(FILES['dictionary'])as d:
        for pg,box in scan.items():
            assert (d[pg-1].rect & fitz.Rect(box[1:])).get_area()>0
    return {'glossary_folded_pdf1_line1_isStandalone':rec,'Nebel_pdf1_printed_xyxy':scan}
def cross():
    doc=source();ret={};panel={}
    for v in editions:
        gr=rows(v)
        cc=[]
        for f,idx in zip(faces[1:],[(3,5,2,4),(2,3,5,6)]):
            W=broad(v,gr[f]);r=set(tuple(t if simple(t)else '*'for t in w.text)for w in W)
            reps=[{tuple(word[k]for k in idx)for word in seq}for seq in [r,{q[::-1]for q in r}]]
            cc.append((len(r),reps))
        ret[v]=cc
        seq=streams(gr['f67r'])
        panel[v]={f:''.join(s for loc,k,s in seq if loc.startswith(f+'.')).count(doc[4])for f in ['f67r1','f67r2']}
        panel[v]['together']=''.join(w for _,_,w in seq).count(doc[4])
    scores={}
    for u,x in ret.items():
        for v,y in ret.items():
            for i,p in enumerate(x[0][1]):
                for j,q in enumerate(y[1][1]):
                    ok=sum(all(s==t or s=='*' or t=='*' for s,t in zip(l,r))for l in p for r in q)
                    scores['%s%d/%s%d'%(u,i,v,j)]=[len(p),len(q),ok]
    assert len(scores)==36 and not any(x[2]for x in scores.values())
    return dict(distinctWindows={k:[a[0],b[0]] for k,(a,b)in ret.items()},BC=scores,f67rUnspacedID5=panel)
def special():
    # A second, whole-source regex test (all A positions) for each assigned map.
    raw=json.loads(Path('erasing.json').read_text())
    d=source();surviving={}
    for tag,r in raw.items():
        if not isinstance(r,dict):continue
        a=text(*tag.split('/'))[0]
        for cc,w,fail,ok in r['cutLog']:
            if not ok:continue
            ww=' '.join(w)
            i=surviving.setdefault(ww,dict(Apred=[],editions=[]))
            i['editions'].append(tag)
            aForms=[]
            for code in eachmap(d[:7],w):
                tokens=[emit(d[j-1],code) for j in ids[0]]
                s=''.join(tokens)
                pattern=''.join('['+c+'?]'for c in s)
                assert re.search(pattern,a)is None
                aForms.append(' '.join(tokens))
            if not i['Apred']:i['Apred']=aForms
            assert aForms==i['Apred']
    return surviving
if __name__=='__main__':
    verify()
    data=dict(lexical=lexical(),cross=cross(),supplement=special())
    print(data['cross']['distinctWindows'])
    print({k:(len(r),sum(w[-1]for w in r)) for k,r in data['lexical']['glossary_folded_pdf1_line1_isStandalone'].items()})
    store('audit.json',data)
