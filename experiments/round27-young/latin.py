"""Literal Latin sequence tests; no stem completion or bridging auto-commands."""
import html, zipfile, xml.etree.ElementTree as E, unicodedata as U
from core import *
M="6600b39f7264ed136659e36bccef6ffa88faef49177baaa02a17f5bf74df70f1"
PH="f21f63b62749f4957309df7de8f69be245e9756f9c23f5e321da78e22d58e897"
def norm(s):
    return s.casefold().translate(str.maketrans({'j':'i','v':'u','æ':'ae','œ':'oe','ſ':'s'}))
def segments(s):
    for i,p in enumerate(re.split(r'[.;?!:]',norm(s)),1):
        w=tuple(re.findall(r'[^\W\d_]+',p))
        if w:yield i,w
def physica():
    f=D/'m27hil-1.html'
    assert hashlib.sha256(f.read_bytes()).hexdigest()==PH
    text=f.read_text(encoding='utf-8')
    groups=set(); cells=set()
    for table in re.findall(r'<tr[^>]*>(.*?)</tr>',text,re.S|re.I):
        head=re.search(r'Physica, 1,\s*(\d+),\s*(\d+)',table)
        if not head:continue
        ch,unit=map(int,head.groups())
        groups.add(ch);cells.add((ch,unit))
        p=table.split('<td>')[-1].split('</td>')[0]
        level=0;parts=[]
        for field in re.split(r'(<[^>]+>)',p):
            if field.startswith('<span'):
                if level==0:parts.append(';')
                level+=1
            elif field.startswith('</span'):level-=1
            elif level==0:
                assert not field.startswith('<')
                parts.append(html.unescape(field))
        assert level==0
        for idx,w in segments(''.join(parts)):yield ch,'I.'+str(ch)+'.'+str(unit)+':'+str(idx),w
    assert groups==set(range(231))and len(cells)==436
def events(e):
    if e.tag in ('note','sic'):return
    if e.tag=='choice':
        el=e.find('corr')
        assert el is not None
        yield from events(el);return
    if e.tag in ('pb','lb'):yield e.tag,e.attrib
    if e.tag in ('p','head'): yield 'begin',e.tag
    if e.text:yield 't',e.text
    for el in e:
        yield from events(el)
        if el.tail:yield 't',el.tail
    if e.tag in ('p','head'):yield 'end',e.tag
def canon():
    f=D/'m26alc.zip'
    assert hashlib.sha256(f.read_bytes()).hexdigest()==M
    with zipfile.ZipFile(f)as z:a=E.fromstring(z.read('alcorpus_0.4.0/Avic_Canon_la.xml'))
    for e in a.iter():e.tag=e.tag.split('}')[-1]
    b=a.findall('.//body/div/div[@type="liber"]')[2];pg=mark='';group=0;ary=[];start=''
    def flush():
        text=U.normalize('NFKC',re.sub(r'\s*∆\s*','', ''.join(ary)))
        for idx,w in segments(text):yield group,'III.'+str(group)+':'+str(idx)+'@'+start+'-'+mark,w
    for tag,v in events(b):
        if tag=='pb':pg=v['n']
        if tag=='lb':
            mark=pg+v['n']
            ary.append('∆' if v.get('break')=='no'else ' ')
        if tag=='t':
            if not start and v.strip():start=mark
            ary.append(v)
        if tag in ('begin','end'):
            yield from flush();ary=[];start='';group+=1
    yield from flush()
def articles():
    src=build('input/LSI_ivtff_0d_original.txt');gen=defaultdict(list)
    given=data('output/decoded_folios.csv')
    for f,d in data('input/voynich_full_transcription.csv').items():
        ev=clean_field(d['text'])
        for arm,v in texts(f,ev,src):
            clauses=decode(v,ctx(f))
            if arm=='given':assert latin(clauses)==given[f]['latin']
            for i,c in enumerate(clauses,1):
                assert c[-1] in verbs and not verbs.intersection(c[:-1])
                gen[arm].append((f,str(f)+':'+str(i),tuple(map(norm,c[:-1]))))
    assert all(len({f for f,_,_ in g})==199 for g in gen.values())and len(gen)==4
    return gen
def grams(a,n):
    for _,at,ws in a:
        for k in range(len(ws)-n+1):yield ws[k:k+n],at,k+1
def counts(a,n):return Counter(g for g,_,_ in grams(a,n))
def match(src,ref):
    yes=[g for g in src if g in ref]
    return dict(windows=sum(src.values()),hits=sum(src[g]for g in yes),types=len(src),matched_types=len(yes),
                reverse_ref=sum(src[g]for g in src if g[::-1]in ref))
def test(a,gen):
    groups=list(dict.fromkeys(g for g,_,_ in a));tr=set(groups[:len(groups)*3//4])
    train=[r for r in a if r[0]in tr];test=[r for r in a if r[0]not in tr]
    out=dict(groups=len(groups),train_groups=len(tr),first_test=test[0][1],segments=len(a),tokens=sum(len(r[-1])for r in a),calibration={},stats={},audit={})
    for n in(1,2,3,5):
        # reversing each held-out segment changes window g to g[::-1];
        # match(reverse_source,ref) equals lookup of source against reverse ref.
        tra=counts(train,n);te=counts(test,n)
        out['calibration'][n]=match(te,tra)
        del tra,te
        score={};order={}
        wcount={k:counts(rows,n)for k,rows in gen.items()}
        wanted=set().union(*wcount.values())
        found={};q=Counter()
        for g,at,idx in grams(a,n):
            if g in wanted:
                q[g]+=1;found.setdefault(g,(at,idx))
        for arm,c in wcount.items():
            score[arm]=match(c,q)
            if n==1:score[arm]['unattested']=sorted(g[0]for g in c if g not in q)
        if n>=2:
            for g,at,idx in grams(gen['given'],n):
                if g not in q or g in order:continue
                order[g]=dict(at=at,offset=idx,reference=found[g],ref_occ=q[g],
                              output_occ={k:v[g] for k,v in wcount.items()})
                if n==3 and len(order)==3:break
            out['audit'][n]=[dict(gram=' '.join(g),**v)for g,v in order.items()]
        out['stats'][n]=score
        del wanted,wcount
    return out
def main():
    verify()
    gen=articles()
    result={k:test(list(fn()),gen)for k,fn in [('HildegardI',physica),('CanonIII',canon)]}
    return result
if __name__=='__main__':print(json.dumps(main(),ensure_ascii=False,indent=2))

