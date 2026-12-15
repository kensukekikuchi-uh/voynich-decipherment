from html.parser import HTMLParser
from collections import Counter
from pathlib import Path
import hashlib,re,json,sys
class Main(HTMLParser):
    def __init__(self, data):
        super().__init__(convert_charrefs=True)
        self.parts=[]; self.blocks=[]; self.active=0
        self.feed(data)
    def handle_starttag(self,name,attrs):
        at=dict(attrs)
        cs=set(at.get('class','').split())
        if name=='div':
            if self.active: self.active+=1
            elif {'plain','notranslate'}<=cs:
                self.parts=[]
                self.active=1
        if self.active and name in {'br','p'}: self.parts.append('\n')
    def handle_endtag(self,name):
        if self.active and name=='div':
            self.active-=1
            if not self.active: self.blocks.append(''.join(self.parts))
    def handle_data(self,data):
        if self.active:self.parts.append(data)
    def body(self,start_title):
        matched=[x for x in self.blocks if x.strip().splitlines()[0]==start_title]
        if len(matched)!=1: raise ValueError(('main body count',len(matched)))
        return matched[0]

def fields(data):
    m=list(re.finditer(r'(?m)^Folio +([0-9]{1,3}[rv][0-9]?)\s*\nGlyphs:\s*(.+)$', data))
    entries=[]; sub=Counter(); english=Counter(); descriptions=Counter(); prose_description_pairs=Counter()
    for i,q in enumerate(m):
        a=q.group(1); inp=tuple(q.group(2).split(' - '))
        assert len(inp)==4 and all(re.fullmatch('[a-z]+',w) for w in inp), (a,inp,repr(q[0]))
        tail=data[q.end():m[i+1].start() if i+1<len(m) else len(data)]
        match=re.search(r'Translation:\s*([^\n]+)\s*Illustration:\s*([^\n]+)',tail)
        assert match,a
        tx=' '.join(match[1].split()); ix=' '.join(match[2].split())
        english[tx]+=1; descriptions[ix]+=1; prose_description_pairs[tx,ix]+=1
        sub[inp]+=1
        entries.append((f'f{a}',inp))
    assert len(set(x[0] for x in entries))==len(entries)
    return entries,{'display_rows':len(entries),'distinct_glyph_tuples':len(sub),'distinct_translation_strings':len(english),
                    'distinct_illustration_descriptions':len(descriptions),
                    'distinct_translation_and_description_pairs':len(prose_description_pairs),
                    'translation_output_multiplicities':sorted(english.values(),reverse=True),
                    'illustration_description_multiplicities':sorted(descriptions.values(),reverse=True),
                    'unique_prefixed_with':dict(Counter(x[0] for k,x in entries))}

def main(q,j,cache=None):
    jt='Deciphering the Voynich Manuscript — Surviving Folios Only (DAI Anchor Method)'
    ot='Deciphering the Voynich Manuscript: The DAI Anchor Method'
    june=Main(Path(q).read_text()).body(jt)
    octo=Main(Path(j).read_text()).body(ot)
    if cache is not None:
        june_cache=Main(Path(cache).read_text()).body(jt)
        assert june==june_cache
    assert all(x in octo for x in ('Folio 1r:', 'Folio 68r:', 'incomplete', 'daiin')) or all(x in octo.lower() for x in ('folio 1r:', 'folio 68r:', 'incomplete','daiin'))
    v,stats=fields(june)
    print(json.dumps({'june_main_sha256':hashlib.sha256(june.encode()).hexdigest(),
           'oct_main_sha256':hashlib.sha256(octo.encode()).hexdigest(),'display_metadata':stats,
           'cohort_first_20':[f for f,x in v[:20]],'all_listed_folios':[f for f,x in v],
           'all_candidate_folios':[ (f,x[0]) for f,x in v ]},ensure_ascii=False,indent=2))

if __name__=='__main__':main(*sys.argv[1:])
