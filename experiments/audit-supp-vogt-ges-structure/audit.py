#!/usr/bin/env python3
"""Hash-pinned Enochian HTML provenance and literal IVTFF counts, no external code execution."""
from collections import Counter, defaultdict
from hashlib import sha256
from html.parser import HTMLParser
from pathlib import Path
import csv
import json
import re
import sys

FROZEN = "7e2e0fa441892530cbde0ac1493abedddad5d530c3496763cdb352392645bc28"
ZODIAC = tuple("f70v2 f70v1 f71r f71v f72r1 f72r2 f72r3 f72v3 f72v2 f72v1 f73r f73v".split())
CANDIDATES = ('otol', 'otal')
SPECS = ('strict', 'allow_comma')

def digest(path):
    return sha256(path.read_bytes()).hexdigest()

def inputs(old, data):
    assert digest(old / 'SHA256SUMS') == FROZEN
    for row in (old / 'SHA256SUMS').read_text().splitlines():
        expected, name = row.split()
        assert digest(old / name) == expected, name
    for row in csv.DictReader((old/'sources.tsv').open(), delimiter='\t'):
        local = data / row['input']
        if row['sha256'] and (local.exists() or row['required']=='yes'):
            assert digest(local) == row['sha256'], local.name

class Node:
    def __init__(self, tag='', attrs=()):
        self.tag=tag
        self.a=dict(attrs)
        self.children=[]
    def has(self,c):
        return c in self.a.get('class','').split()
    def content(self):
        return ''.join(t if isinstance(t,str) else t.content() for t in self.children)
    def tags(self,c):
        return [t for t in self.children if not isinstance(t,str) and t.has(c)]
    def one(self,c):
        t=self.tags(c)
        assert len(t)==1, (c,len(t),self.a)
        return t[0]
    def walk(self,c):
        if self.has(c):
            yield self
        for t in self.children:
            if not isinstance(t,str):
                yield from t.walk(c)

class Parser(HTMLParser):
    void=set('area base br col embed hr img input link meta param source track wbr'.split())
    def __init__(self,text):
        super().__init__(convert_charrefs=True)
        self.root=Node()
        self.stack=[self.root]
        self.feed(text)
        self.close()
    def handle_starttag(self,t,a):
        x=Node(t,a)
        self.stack[-1].children.append(x)
        if t not in self.void:
            self.stack.append(x)
    def handle_data(self,data):
        self.stack[-1].children.append(data)
    def handle_endtag(self,tag):
        for i in range(len(self.stack)-1,0,-1):
            if self.stack[i].tag==tag:
                del self.stack[i:]
                return

def read_json(path, encoding="utf-8-sig"):
    return json.loads(re.sub(r'(?m)^\s*//[^\n]*', '', path.read_text(encoding)))

def report(data,f):
    doc=Parser((data/(f+'_report.html')).read_text('utf8',errors='replace')).root
    out=Counter()
    own=[]; ordinary_ges=[]; parentage=[]
    for sec in doc.walk('text-chunk'):
        lines=sec.one('text-chunk-lines').tags('text-line')
        if not lines:
            continue
        block=sec.a['id']
        modes={}
        for ln in lines:
            mode=ln.one('text-line-intro').content().split(':')[0]
            assert mode not in modes,(f,block,mode)
            modes[mode]=ln.one('text-line-content').tags('line-segment')
        a,b=modes['Voynich Interlinear'],modes['Phonological Match']
        assert len(a)==len(b)
        for i,(src,opts) in enumerate(zip(a,b),1):
            out['input_segments']+=1
            token=src.one('segment-options').one('option-first').one('option-text').content()
            candidates=opts.one('segment-options').tags('segment-option')
            scored=[]; hyp=[]; rep=[]
            for p in candidates:
                text=p.one('option-text').content().strip()
                title=p.a.get('title','')
                if p.has('option-hypo'):
                    hyp.append((text,p.one('option-definition').content().strip(),p.has('option-first')))
                    assert 'Romlex:' not in title.splitlines()[0]
                elif p.has('option-repr'):
                    rep.append(text)
                else:
                    lex=title.split(':')[0]
                    assert lex in {'Romlex','SHS'},(f,block,i,lex)
                    scored.append((lex,text,p.one('option-definition')))
                    out['ordinary_'+lex] += 1
                    if (lex,text)==('Romlex','ges'):
                        ordinary_ges.append([block,i,token,len(scored)])
            if token=='otol':
                own.append({'locus':block,'slot':i,
                    'hypotheses':hyp,'separate_literal':rep,
                    'ordinary_Romlex':sum(d[0]=='Romlex' for d in scored),
                    'ordinary_SHS':sum(d[0]=='SHS' for d in scored),
                    'ordinary_exact_day_or_dawn':sum(
                        any(re.match(r'^(?:[A-Za-z. ]+: )?(?:day|dawn)(?:[,;] (?:day|dawn))? \([^()]+\)$',s.strip(),re.I)
                            for s in d.children if isinstance(s,str)) for _,_,d in scored)})
            if any("Romani 'ges'" in h[1] for h in hyp):
                parentage.append((block,i,token))
    assert parentage==[(h['locus'],h['slot'],'otol') for h in own]
    return {**dict(out),'otol_cases':own,'ordinary_exact_ges':ordinary_ges,'displayed_date':next(doc.walk('subtitle')).content()}

HEADER=re.compile(r'^<(f\d+[rv]\d*)>\s+(.*)$')
LOCUS=re.compile(r'^<((f\d+[rv]\d*)\.\d+),.([A-Za-z0-9]{2})>\s*(.*)$')
CLEAN_BASIC=re.compile(r'^[a-z]+$')

def read_ivtff(p):
    rows=[]; metadata={}
    for raw in p.read_text('latin1').splitlines():
        m=HEADER.match(raw)
        if m:
            metadata[m[1]]=m[2]; continue
        m=LOCUS.match(raw)
        if m:
            # Dot or comma are deliberate stress-test boundaries. Non-text layout marks are
            # stripped only if clearly metadata/unencoded; <->, @ escapes etc remain barriers.
            text=re.sub(r'<![^>]*>|<[%$~]>', '', m[4])
            rows.append((m[1],m[2],m[3],text))
    assert set(f for f,s in metadata.items() if re.search(r'\$I=Z(?=\s|>)',s)) == set(ZODIAC)
    return rows

def flags(s,mode):
    chunks=[x.strip() for x in (re.split(r'[.,]',s) if mode=='allow_comma' else s.split('.'))]
    valid=[w if CLEAN_BASIC.fullmatch(w) else '' for w in chunks]
    flags={}
    for form in CANDIDATES:
        whole=valid.count(form)
        first_exact=int(bool(valid and valid[0]==form))
        first_longer=int(bool(valid and valid[0].startswith(form) and len(valid[0])>len(form)))
        flags[form]=(whole,first_exact,first_longer)
    return flags

def census(rows):
    ret={mode:{} for mode in SPECS}
    hits={}
    for mode in SPECS:
        obs=defaultdict(Counter)
        per_locus={}
        for locus,leaf,kind,text in rows:
            values=flags(text,mode)
            has_unassertable=bool(re.search(r'[^a-z.\s]' if mode=='strict' else r'[^a-z.,\s]',text))
            if kind=='Lz' and leaf in ZODIAC:
                groups=[leaf, 'all_Lz']
                per_locus[locus]=values
            elif kind=='Cc' and leaf in ZODIAC:
                groups=['Cc_zodiac']
            else:
                groups=['other_rows']
            for group in groups:
                item=obs[group]
                item['rows']+=1
                item['rows_with_nonbasic_or_uncertain_in_selected_split']+=has_unassertable
                for form,(whole,first_exact,first_longer) in values.items():
                    for field,val in zip(('token_total','row_has_word','first_word_equal','first_longer'),(whole,bool(whole),first_exact,first_longer)):
                        item[form+'_'+field]+=val
        ret[mode]={k:dict(v) for k,v in obs.items()}
        hits[mode]=per_locus
    return ret,hits

def physical_joint(a,b):
    assert a.keys()==b.keys()
    out=Counter(); selected={}
    for j in CANDIDATES:
        for idx,field in enumerate(('row_has_word','first_word_equal','first_longer')):
            positive_a={loc for loc,t in a.items() if t[j][idx]}
            positive_b={loc for loc,t in b.items() if t[j][idx]}
            name=j+'_'+field
            out[name+'_both']=len(positive_a & positive_b)
            out[name+'_either']=len(positive_a | positive_b)
            selected[name]={'ZL_only':sorted(positive_a-positive_b),'IT_only':sorted(positive_b-positive_a),'same_locus_both':sorted(positive_a&positive_b)}
    # Allow either of the two recorded variants, but keep attested words and prefixes separate.
    for idx,field in enumerate(('row_has_word','first_word_equal','first_longer')):
        sa={loc for loc,t in a.items() if any(t[j][idx] for j in CANDIDATES)}
        sb={loc for loc,t in b.items() if any(t[j][idx] for j in CANDIDATES)}
        name='either_spelling_'+field
        out[name+'_both']=len(sa & sb)
        out[name+'_either']=len(sa | sb)
        selected[name]={'ZL_only':sorted(sa-sb),'IT_only':sorted(sb-sa),'same_locus_both':sorted(sa&sb)}
    return (dict(out),selected)

def main():
    old,cache=map(Path,sys.argv[1:3])
    inputs(old,cache)
    reports={f:report(cache,f) for f in ('f70v1','f71r','f32r')}
    conf=read_json(cache/'old-hypotheses.json','cp1252')
    assert digest(cache/'old-hypotheses.json')==digest(cache/'pinned-hypotheses.json')
    group=next(g for g in conf['hypotheses'] if any(e['input']=='otol' for e in g['entries']))
    entry=next(e for e in group['entries'] if e['input']=='otol')
    patt=read_json(cache/'old-vogt.json')['patterns']
    table={e['input']:e['repr'] for e in patt if e['input'] in ['o','t','l']}
    literal=''.join(table[x] for x in 'otol')
    assert all(o['separate_literal']==[literal] and o['hypotheses']==[('otol',entry['definition'],True)] for r in reports.values() for o in r['otol_cases'])
    rom=read_json(cache/'romlex17.json')
    man=Parser((cache/'manchester_ges.html').read_text('utf8',errors='replace')).root
    def tag_walk(n,tag):
        if n.tag==tag:
            yield n
        for c in n.children:
            if not isinstance(c,str):
                yield from tag_walk(c,tag)
    man_hits=[]
    for tr in tag_walk(man,'tr'):
        cells=[c for c in tr.children if not isinstance(c,str) and c.tag=='td']
        for i,c in enumerate(cells[:-1]):
            if any('YU004_day.wav' in x.a.get('href','') for x in tag_walk(c,'a')):
                man_hits.append(cells[i+1].content().strip())
    assert man_hits==['ges']
    zs={tag:census(read_ivtff(cache/name)) for tag,name in [('ZL','ZL3b-n.txt'),('IT','IT2a-n.txt')]}
    for tag,(rs,h) in zs.items():
        assert rs['strict']['all_Lz']['rows']==299
        assert len(h['strict'])==299 and rs['strict']['Cc_zodiac']['rows']==36
    joint={}
    for mode in SPECS:
        sums,where=physical_joint(zs['ZL'][1][mode],zs['IT'][1][mode])
        joint[mode]={'counts':sums,'locations':where}
    targeted={}
    for tag,name in [('ZL','ZL3b-n.txt'),('IT','IT2a-n.txt')]:
        targeted[tag]={}
        for locus,leaf,kind,s in read_ivtff(cache/name):
            if locus in ('f70v1.11','f71r.13','f71r.1'):
                targeted[tag][locus]={'IVTFF_kind':kind,'strict':flags(s,'strict'),'allow_comma':flags(s,'allow_comma')}
    out={'report':reports,'config':{'group':group['id'],'entry':entry,'literal':literal},
         'targeted_loci':targeted,
         'lexicon':{'entries':len(rom['Entries']),'exact_ges_rows':[t for t in rom['Entries'] if t['Lemma']=='ges'],'YU004_label':man_hits[0]},
         'census':{tag:r for tag,(r,h) in zs.items()},'same_locus_two_transcriptions':joint}
    print(json.dumps(out,ensure_ascii=False,sort_keys=True,indent=2))

if __name__=='__main__':
    main()
