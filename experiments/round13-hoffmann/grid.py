"""Hoffmann draft 10 (October 2025). Formal names only; no medical instruction.
Uses source HTML's public document text and its adjacent EVA, not displayed legacy font shapes.
"""
import re, hashlib, html, sys, json, functools
from pathlib import Path
URL='https://www.academia.edu/144430098/The_solution_to_the_Voynich_Manuscript_12Oct25_10th_draft'
H={(39,48):'da677a906e6d6d4c1b435176c9ee234084c8726d7d7ddd719b2ed95458e6cec3',
   (140,143):'5fe5ecf7700d5a12c79d6d6f18cb7e2293200f26311abef6eab4757fa1b667fa',
   (183,183):'dd657ee3624dc698d2c1c16a25cbf817bf7084e5853ea28549f856b881f69d23',
   (504,620):'b572084980966bff04e6dc43213d96b194ba5d7c0d4dcabf9c6b3cacd2e8fb55',
   (621,853):'7ffd8c6cdc6e7f26f38de89e6f805163a17b012ee063037b376e5aa6204711b7'}
def doc(f):
    s=Path(f).read_text()
    assert 'content="Don Hoffmann"' in s and 'Attachment_124975029' in s
    t=html.unescape(s.split('<div class="plain notranslate">',1)[1].split('</div>',1)[0])
    pages=['']+t.split('\f')
    for (a,b),sha in H.items():
        assert hashlib.sha256('\f'.join(pages[a:b+1]).encode()).hexdigest()==sha,(a,b)
    return pages
# Mapping to EVA, derived from glyph and explicit EVA rows pp 2-2 ... 2-7, not from Chapter 7.
E=dict(zip('1#FHGKMmnNPZiz48acfheogpsy9k','ch sh cfh ckh cph cth iiin iin in n im iir i ir q d a e f k l o p m s r y t'.split(),strict=True))
R={v:k for k,v in sorted(E.items(),key=lambda iv:-len(iv[1]))}
def glyphs(w):
    out=''
    while w:
        piece=next((s for s in R if w.startswith(s)),None)
        if piece is None:return None
        out+=R[piece]
        w=w[len(piece):]
    return out
def eva(w):
    return ''.join(E[c] for c in w)
def first(pages,printed=False):
    morphs=[]
    for i in range(42,46):
        s=pages[i].split('This group of codes is Group I.')[0]
        starts=[x for x in re.finditer('[\uf000-\uf0ff]+',s) if re.search('[\uf021-\uf0ff]',x.group())]
        for j,x in enumerate(starts):
            vals=''.join(chr(ord(u)-0xf000) for u in x.group()).split()
            # Compare with printed EVA. One q row on p.2-6 is missing its EVA heading.
            rest=s[x.end():starts[j+1].start() if j+1<len(starts) else len(s)]
            before=rest.split('EVA')[0].split('p, p(dw)l')[0]
            printed=re.findall('[a-z]+',re.sub('glyphs?','',before))
            assert len(vals)==len(printed),(i,j,vals,printed)
            for v,e in zip(vals,printed):
                if eva(v)!=e:assert (i,j,v,e,eva(v))==(45,0,"9kcco","ykeeo","yteeo"),(i,j,v,e,eva(v))
                morphs.append(glyphs(e) if printed else v)
    assert len(set(morphs))==len(morphs)
    return frozenset(morphs)
def gl(words):
    a=tuple(glyphs(x) for x in words.split())
    assert None not in a
    return a
II=gl('d f i ir k s t')
III=gl('a al ch che cho ee eo eote o ok ol sh she y')
IV=gl('a da do e l o m ra ro s')
V=gl('cfh ckh cph cth d f iir im ir k l m o p r t')
WET=gl('iiin iin in n s')
DRY=gl('chy ny sy y')
EXCEPTIONS=set('cheda da dchee dshe lshee okai otch sa sha she shee shes daiin dy'.split())
class Grammar:
    def __init__(self,pages,extra=True,printed=False):
        self.base=first(pages,printed)
        self.I=self.base.union(gl('oka otar') if extra else [])
    def parses(self,w,mode=0):
        """mode0 Ch2; 1 allows IV,V,y; 2 all ordered with V/VI present.
        Enumerate in indivisible glyphs. Slot numbers are one-based in reports.
        """
        s=glyphs(w)
        if not s:return []
        if len(s)==1:return [(s,'','','','','')] if s in self.I else []
        out=[]
        def take(z,choices):
            for code in choices:
                if not code:yield z,''
                elif len(z)>len(code) and z.endswith(code):yield z[:-len(code)],code
        for z,u in take(s,WET+DRY+('',)):
            for z1,n in take(z,(V if mode==2 or u in ('','9') else ())+('',)):
                if not u and not n:continue
                use_iv=mode==2 or u in WET or not u or (mode==1 and n)
                for stem,m in take(z1,(IV if use_iv else ())+('',)):
                    for k in range(1,len(stem)+1):
                        herb=stem[:k]
                        if herb not in self.I:continue
                        for char in ('',)+II:
                            if not stem[k:].startswith(char):continue
                            part=stem[k+len(char):]
                            if part and part not in III:continue
                            parse=(herb,char,part,m,n,u)
                            assert ''.join(parse)==s
                            out.append(parse)
        return out
    @staticmethod
    def priority(t):
        return tuple(len(t[i]) for i in (5,4,3,0))
    def best(self,parses):
        if not parses:return []
        r=max(map(self.priority,parses))
        return [p for p in parses if self.priority(p)==r]
    def summary(self,w):
        z=self.parses(w)
        return {'word':w,'glyphs':glyphs(w),'chapter3_override':w in EXCEPTIONS,
          'legal':[pretty(a) for a in z],'preferred':[pretty(a) for a in self.best(z)]}
def pretty(s):
    return ' '.join(str(i)+':'+eva(x) for i,x in enumerate(s,1) if x)
if __name__=='__main__':
    g=Grammar(doc(sys.argv[1]))
    print(json.dumps({'base_count':len(g.base),'with_extra':len(g.I),'examples':[g.summary(w) for w in ('otal','daiin','ch','she','dy')]},indent=1))
