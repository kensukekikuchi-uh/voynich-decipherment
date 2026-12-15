"""Preserve claims about punctuation as claims about the edition, not unseen manuscript ink."""
from core import *
from donors import ET,zipfile,U,GER,UD,ck,pages,germ_word,norm,diplomatic,E,LAT,VIENNA
from envelope import rawg
class Word(NamedTuple):
    w:str; raw:str; loc:str; first:str; last:str; anno:bool; skips:tuple
def marks(s):return any(U.category(k)[0]=='P'for k in s)
def ref(n):
    old=n=='F120plus';f='F120'if old else n
    u=ET.parse(ck(E/(f+'.xml'),GER[f]));line=pages(u)
    skipped=[]
    for tok in u.iter('token'):
        a,b=line[tok.get('id')];d=''.join(a);e=''.join(b)
        for q in tok.findall('tok_anno'):
            raw=q.get('utf');v=germ_word(q)
            if n=='F120' and (({a[0],b[0]}&{'055','056'})or raw.lower()in('o','c\u0301')):
                skipped.append('exclusion');continue
            if not v:
                skipped.append('printed'if marks(raw)else'other');continue
            yield Word(v[1],raw,q.get('id')+'@'+d,d,e,q.find('punc')is not None,tuple(skipped));skipped=[]
def ud(n):
    skipped=[]
    for ix,line in enumerate(ck(LAT/(n+'.txt'),UD[n]).read_text().splitlines()):
        if not line.startswith('# text = '):continue
        for j,raw in enumerate(line[9:].split()):
            s=norm(raw)
            if not s:
                skipped.append('printed'if marks(raw)else'other');continue
            yield Word(s,raw,f'row{ix+1}:{j+1}',str(ix),str(ix),False,tuple(skipped));skipped=[]
def vienna(n):
    skipped=[]
    with zipfile.ZipFile(VIENNA)as z:
        for path in sorted(k for k in z.namelist()if f'/{n}/final/'in k and k.endswith('.xml')):
            for i,r in enumerate(ET.fromstring(z.read(path)).findall('.//{*}TextLine/{*}TextEquiv/{*}Unicode')):
                ix=Path(path).stem+'.'+str(i+1)
                for j,raw in enumerate((r.text or '').split()):
                    s=diplomatic(raw)
                    if not s:
                        skipped.append('printed'if marks(raw)else'other');continue
                    yield Word(s,raw,ix+':'+str(j+1),ix,ix,False,tuple(skipped));skipped=[]
def label(a,b):
    if 'exclusion'in b.skips:return'exclusion'
    if 'printed'in b.skips or marks(a.raw[-1:])or marks(b.raw[:1]):return'printed'
    if a.anno:return'editorial'
    if a.last!=b.first:return'line'
    if 'other'in b.skips:return'other'
    return'no_mark'
def classify(n,rows):
    z={};sites=[]
    for a,b in zip(rows,rows[1:]):
        k=label(a,b)
        t=z.setdefault(k,dict(n=0,normalized=0,exact=0));t['n']+=1
        if a.w!=b.w:continue
        same=int(a.raw==b.raw);t['normalized']+=1;t['exact']+=same
        sites.append(dict(left=a.loc,right=b.loc,kind=k,exact=bool(same),key=code(a.w),
                          circle=a.raw==b.raw=='o',both_marked=a.anno and b.anno))
    assert sum(v['n']for v in z.values())==len(rows)-1
    return z,sites
def main():
    corpus,f=source.corpus();corpus['F120plus']=rawg()
    scores={};refs={}
    for n,words in corpus.items():
        raw=ref(n)if n in GER or n=='F120plus' else ud(n)if n in UD else vienna(n)
        seq=list(raw);assert [q.w for q in seq]==words
        counts,sites=classify(n,seq)
        scores[n]=dict(strata=counts,n=len(words),circles=sum(s['circle']for s in sites),equal=len(sites),exact=sum(s['exact']for s in sites))
        refs[n]=sites
        print(n,scores[n]['equal'],scores[n]['exact'],scores[n]['circles'],[(tag,t['normalized'],t['exact'])for tag,t in counts.items()if t['normalized']])
    write('marks.json',scores);write('mark_sites.json.gz',refs,True)
if __name__=='__main__':main()

