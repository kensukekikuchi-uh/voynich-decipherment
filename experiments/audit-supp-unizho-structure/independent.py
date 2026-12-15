#!/usr/bin/env python3
"""Independently check output-structure only. Does not reproduce Japanese labels or the source article."""
from argparse import ArgumentParser
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from html.parser import HTMLParser
import ast
import gzip
import json
from pathlib import Path
import re

PUBLISHED=('f75r','f75v','f76r','f78r')
NEW_LEAVES=('f76r','f78r')
PARAGRAPH={'P','P1','P2','P3','P4','R'}
PFX=('qo','ch','sh','ok')


def digest(b):
    return sha256(b).hexdigest()


class TheArticle(HTMLParser):
    """Track numbered headline and the two data fields; ignore non-table prose."""
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.block=None;self.buf=[]
        self.face=self.number=None
        self.eva={};self.entries={}
    def handle_starttag(self,tag,attr):
        if tag in ('h2','h3','li'):
            self.block=tag;self.buf=[]
    def handle_data(self,s):
        if self.block:
            self.buf.append(s)
    def handle_endtag(self,tag):
        if self.block!=tag:
            return
        t=''.join(self.buf).strip()
        self.block=None
        if tag=='h2':
            s=re.search(r'\b(f7[0-9][rv])\b',t)
            self.face=s[1] if s and s[1] in PUBLISHED else None
            self.number=None
        elif tag=='h3':
            s=re.fullmatch(r'Line\s*([0-9]+)',t)
            self.number=int(s[1]) if s else None
        elif self.face and self.number is not None:
            k=self.face,self.number
            if t.startswith('EVA原本:'):
                assert k not in self.eva
                self.eva[k]=t.partition(':')[2].strip()
            if t.startswith('概念マッピング:'):
                assert k not in self.entries
                self.entries[k]=[q.strip('*') for q in t.partition(':')[2].split()]


def extract(s):
    doc=TheArticle();doc.feed(s);doc.close()
    assert set(doc.entries)==set(doc.eva)
    return doc.entries,doc.eva


def interlinear(raw):
    for n,t in enumerate(raw.splitlines(),1):
        if not t.startswith('<f') or '>' not in t:
            continue
        header,body=t[1:].split('>',1)
        loc,sep,wit=header.rpartition(';')
        parts=loc.split('.')
        if len(parts)!=3 or not sep:
            continue
        f,s,num=parts
        if f not in PUBLISHED or not num.isnumeric():
            continue
        yield ((f,int(num)),s,wit,n,body.strip())


def lex(body, labels=True, keep_star=False):
    by=re.compile(r'\{([^{}]*)\}')
    clean=by.sub(lambda m:'.'+m[1][6:]+'.' if labels and m[1].startswith('label:') else '',body)
    variants=r'[^a-z*.,= \-]' if keep_star else r'[^a-z.,= \-]'
    for layout in ('=',',','-',' '):
        clean=clean.replace(layout,'.')
    return [s for s in re.sub(variants,'',clean).split('.') if s]


def combine(sources,*,labels=True,keep_star=False,where=None,who=None,distinct=True,segment_key=False):
    out=defaultdict(list); seen=defaultdict(set)
    for face,seg,wit,line,txt in sources:
        if (where and seg not in where) or (who and wit!=who):
            continue
        for i,w in enumerate(lex(txt,labels,keep_star),1):
            fingerprint=(seg,i,w) if segment_key else (i,w)
            if distinct and fingerprint in seen[face]:
                continue
            seen[face].add(fingerprint)
            out[face].append((w,seg,wit,line,i))
    return out


def echoes(o):
    return [(i,x[1:-1]) for i,x in enumerate(o) if x[0]=='[' and x[-1]==']']


def fit(x,o):
    return len(o)==len(x) and all(x[i][0]==v for i,v in echoes(o))


def fit_unstacked(records,o,opt):
    return any(fit([(w,) for w in lex(raw,mode)],o)
               for s,_,_,raw in records if opt is None or s in opt for mode in (True,False))


def probes(ref, raw, old_result, older):
    held=sorted(k for k in ref if k[0] in NEW_LEAVES)
    pilot=[('f75r',i) for i in range(1,7)]
    variants={
        'main':combine(raw),
        'no_embedded_label':combine(raw,labels=False),
        'full_without_deduplicate':combine(raw,distinct=False),
        'paragraph_all':combine(raw,where=PARAGRAPH),
        'paragraph_H':combine(raw,where=PARAGRAPH,who='H'),
        'one_H_even_across_segments':combine(raw,who='H'),
        'retain_segment_in_deduplication_key':combine(raw,segment_key=True),
        'retain_raw_star_uniformly':combine(raw,keep_star=True),
    }
    raw_by_face=defaultdict(list)
    for k,*row in raw:
        raw_by_face[k].append(row)
    stat={}
    for mode,v in variants.items():
        ok=[k for k in held if fit(v.get(k,[]),ref[k])]
        stat[mode]=dict(held_total=len(held),passes=len(ok),
                        informative_passes=sum(bool(echoes(ref[k])) for k in ok),
                        lengths=sum(len(v.get(k,[]))==len(ref[k]) for k in held),
                        faces={f:sum(k[0]==f for k in ok) for f in NEW_LEAVES},
                        calibration=sum(fit(v.get(k,[]),ref[k]) for k in pilot),
                        f78r35_match=fit(v.get(('f78r',35),[]),ref[('f78r',35)]),
                        f78r15_match=fit(v.get(('f78r',15),[]),ref[('f78r',15)]))
    for mode,types in [('any_single_paragraph',PARAGRAPH),('any_single_all_segments',None)]:
        ok=[k for k in held if fit_unstacked(raw_by_face[k],ref[k],types)]
        stat[mode]=dict(held_total=len(held),passes=len(ok))
    main=variants['main']
    for only in ['retain_segment_in_deduplication_key','retain_raw_star_uniformly']:
        z=variants[only]
        stat[only]['published_stream_changes']=sum(z.get(k,[])!=main.get(k,[]) for k in ref)
        stat[only]['held_stream_changes']=sum(z.get(k,[])!=main.get(k,[]) for k in held)
        stat[only]['held_gained_addresses']=[list(k) for k in held if fit(z.get(k,[]),ref[k]) and not fit(main.get(k,[]),ref[k])]
        stat[only]['held_lost_addresses']=[list(k) for k in held if not fit(z.get(k,[]),ref[k]) and fit(main.get(k,[]),ref[k])]
    # Count structure with no Japanese labels in the output.
    known={}
    for k in pilot:
        assert fit(main[k],ref[k])
        for (word,*_),value in zip(main[k],ref[k]):
            assert known.setdefault(word,value)==value
    passed_w=[k for k in held if fit(main.get(k,[]),ref[k])]
    p=list((w,o) for k in passed_w for (w,*_),o in zip(main[k],ref[k]) if w in known)
    good_labels=[(w,c) for w,c in p if not c.startswith('[') and known[w]==c]
    inverse=Counter(known.values())
    assert len(known)==81
    assert len(p)==421 and len(good_labels)==290
    stats=dict(calibration_types=len(known),matched_rows_all=sum(fit(main.get(k,[]),o) for k,o in ref.items()),
               held_matching_literal_slots=sum(len(echoes(ref[k])) for k in passed_w),
               held_distinct_informative=sum(bool(echoes(ref[k])) for k in held),
               held_slots_in_matching_lines=sum(len(ref[k]) for k in passed_w),
               held_lexicon_units=len(p),held_retained_input=sum(known[w].startswith('[') for w,_ in p),
               held_lexicon_right=sum(known[w]==c for w,c in p),
               held_nonliteral_words=len(set(w for w,c in good_labels)),
               held_nonliteral_classes=len(set(c for _,c in good_labels)),
               held_many_to_one=sum(inverse[c]>1 for _,c in good_labels))
    for key in ['main','no_embedded_label','full_without_deduplicate','paragraph_all','paragraph_H','one_H_even_across_segments','any_single_paragraph']:
        assert stat[key]['passes']== older[key],key
    assert stats['held_matching_literal_slots']==old_result['primary_echoes']
    return stat,stats


def fine_holdout(tokens):
    tt=tokens.split(',')
    @lru_cache(None)
    def go(i):
        if i==len(tt):
            return 0
        def value(x):
            return 3 if x.startswith(PFX) or not re.fullmatch('[a-z]+',x) else -7
        return max(value(''.join(tt[i:j]))+go(j) for j in range(i+1,len(tt)+1))
    return go(0)


def physical(text):
    out=[]
    for t in text.splitlines():
        if not t.startswith('<f'): continue
        head,_,body=t[1:].partition('>')
        face_no,_,code=head.rpartition(',')
        if len(code)!=3 or code[1:]!='P0':continue
        f,_,n=face_no.rpartition('.')
        if f in PUBLISHED or not re.fullmatch(r'f(?:7[5-9]|8[0-4])[rv]',f):
            continue
        b=re.sub(r'<([^>]+)>',lambda m:'.' if m[1] in {'-','~'} else '',body.strip())
        assert not re.search(r'\s|\[[^]]*[,.]',b)
        out.append(((f,int(n)),[w for w in b.split('.') if w]))
    return out


def edgecount(rows):
    def exact(t):return bool(re.fullmatch('[a-z]+',t))
    a={}
    for name,sp in [('splits',True),('joins',False)]:
        e=[(p,[y for x in r for y in (x.split(',') if sp else [x.replace(',','')])]) for p,r in rows]
        ends=[(p,v[-1]) for p,v in e]; starts=[(p,v[0]) for p,v in e]
        tok=[w for p,v in e for w in v]
        good=[w for w in tok if exact(w)]
        end_known=[v for p,v in ends if exact(v)]
        d=sum(x.endswith('dy') for x in end_known)
        z=dict(lines=len(e),known=len(good),prefix=sum(w.startswith(PFX) for w in good),
               unknown=len(tok)-len(good),known_dy_end=d,known_nondy_end=len(end_known)-d,
               known_total_dy=sum(w.endswith('dy') for w in good),
               o_head=sum(exact(v) and v.startswith('o') for p,v in starts),
               o_total=sum(w.startswith('o') for w in good),
               known_total_am_suffix=sum(w.endswith('am') for w in good),
               known_am_suffix_at_end=sum(exact(v) and v.endswith('am') for p,v in ends),
               exact_fachys=good.count('fachys'),exact_am=good.count('am'),
               f77r_9=[v for p,v in ends if p==('f77r',9)],
               nonterminal_am_suffix=[[p,i+1] for p,v in e for i,w in enumerate(v[:-1]) if exact(w) and w.endswith('am')])
        a[name]=z
    a['hypothetical_threshold70_max']=sum(fine_holdout(t) for _,r in rows for t in r)
    return a


def misc_source_audit(s):
    from lxml.html import fromstring
    code=fromstring(s).xpath('//pre/code')[0].text_content()
    tree=ast.parse(code)
    f=[n for n in tree.body if isinstance(n,ast.FunctionDef)]
    return {'code_digest':digest(code.encode()),'functions':[n.name for n in f],
            'method_attributes':sorted({a.attr for a in ast.walk(tree) if isinstance(a,ast.Attribute)}),
            'contains_geometric_solver_imports':any(isinstance(x,(ast.Import,ast.ImportFrom)) and any(n.name!='collections' for n in x.names) for x in ast.walk(tree))}


def main():
    a=ArgumentParser()
    for n in ['article_folder','evt_folder','modern_folder','frozen']:
        a.add_argument(n,type=Path)
    q=a.parse_args();p=q.frozen
    sources=json.loads((p/'SOURCES.json').read_text())
    dest={'42japi.json':q.article_folder,'42j.htm':q.article_folder,'text16e6.evt.gz':q.evt_folder}
    data={}
    for f,meta in sources.items():
        data[f]=(dest.get(f,q.modern_folder)/f).read_bytes()
        assert digest(data[f])==meta['sha256']
    api=json.loads(data['42japi.json'])['article']
    assert digest(api['body_html'].encode())==sources['42japi.json']['body_sha256']
    ref,inputs=extract(api['body_html'])
    assert (ref,inputs)==extract(data['42j.htm'].decode('utf-8'))
    input_stats=dict(faces=dict(Counter(k[0] for k in inputs)),all=len(inputs),
                     n_nonempty=sum(bool(t) for t in inputs.values()),
                     visible_literal_slots=sum(len(echoes(v)) for v in ref.values()))
    evtext=gzip.decompress(data['text16e6.evt.gz']).decode('latin-1')
    raw=list(interlinear(evtext))
    old=json.loads((p/'result.json').read_text()); edges=json.loads((p/'edges.json').read_text())
    older={'main':84,'no_embedded_label':81,'full_without_deduplicate':0,
           'paragraph_all':edges['fair']['paragraph_all']['unseen_leaves']['literal_ok'],
           'paragraph_H':edges['fair']['paragraph_H']['unseen_leaves']['literal_ok'],
           'one_H_even_across_segments':edges['fair']['all_H']['unseen_leaves']['literal_ok'],
           'any_single_paragraph':edges['fair']['any_one_paragraph']['unseen_leaves']['literal_ok']}
    metrics,learning=probes(ref,raw,old['index']['unseen_leaves'],older)
    selection=defaultdict(dict)
    for k,s,w,n,t in raw:
        if k==('f78r',1) and s in {'X','P'} or s=='X' and k==('f78r',2):
            x=lex(t)
            selection[s+'.'+str(k[1])][w]=dict(
                physical_archive_file_line=n,
                words=len(x),last=x[-1] if x else None)
    a=combine(raw)[('f78r',1)]
    assert [(x[1],x[2],x[4]) for x in a[11:13]]==[('X','H',1),('X','V',1)]
    pos=dict(sorted(selection.items()))
    alt={'old_right_label_is_separate':pos['X.2']['H']['last']!=pos['X.1']['H']['last'],
         'star_form_origin':[(n,w) for (k,s,w,n,t) in raw if k==('f78r',35) and 'she*' in t],
         'end_landing_refs':{i+1:[a[i][1],a[i][2],a[i][3],a[i][4]] for i in (6,8,10,11,12)}}
    e={k:edgecount(physical(data[k].decode('latin-1'))) for k in sources if k.endswith('.txt')}
    assert e['ZL3b-n.txt']['hypothetical_threshold70_max']==edges['counts']['ZL3b_P0']['B_rest']['threshold_max']
    print(json.dumps(dict(article=input_stats,heldout=metrics,mapping=learning,archive_excerpt_locations_only=alt,
                          position_confirmations=pos,physical_chapter=e,public_code=misc_source_audit(api['body_html'])),
                     indent=2,ensure_ascii=False,sort_keys=True))


if __name__=='__main__':
    main()
