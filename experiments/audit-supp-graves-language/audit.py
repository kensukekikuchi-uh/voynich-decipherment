"""R70 non-author audit of fixed display boundaries, numbers and image packaging."""
from argparse import ArgumentParser
from collections import Counter,defaultdict
from csv import DictReader
from hashlib import sha256
from io import BytesIO
from pathlib import Path
import json,re
from lxml import html
from PIL import Image,ImageDraw,ImageFont

P=ArgumentParser()
P.add_argument('root',type=Path,help='The fixed voynich-decipherment directory')
P.add_argument('sources',type=Path,help='Pinned HTML, JPEG, and optional anonymous plate under names listed in README')
args=P.parse_args()
r=args.root/'round70-graves-dai-anchor'
out=json.loads((r/'results.json').read_text())['editions']
display=json.loads((r/'display.json').read_text())
sha=lambda b:sha256(b).hexdigest()
with (r/'SOURCES.tsv').open() as h:
    pins={i['item']:(i['sha256'],i['source'])for i in DictReader(h,delimiter='\t')}
with (r/'BOXES.tsv').open() as h:
    boxes=list(DictReader(h,delimiter='\t'))
def pin(p,key):
    b=p.read_bytes()
    assert sha(b)==pins[key][0],(p.name,key,sha(b))
    return b
def extract(data,target):
    g=html.fromstring(data,parser=html.HTMLParser(encoding='utf-8',no_network=True))
    items=[i.text_content()for i in g.xpath("//div[contains(concat(' ',normalize-space(@class),' '),' plain ') and contains(concat(' ',normalize-space(@class),' '),' notranslate ')]")]
    q=[t for t in items if t.lstrip().splitlines()[0]==target]
    assert len(q)==1
    return q[0],items
def folio(i):return int(re.search(r'\d+',i)[0])
def reading():
    j,allj=extract(pin(args.sources/'june.html','June primary HTTP capture'),
      'Deciphering the Voynich Manuscript — Surviving Folios Only (DAI Anchor Method)')
    jo,_=extract(pin(args.sources/'june-alt.html','June alternate public capture'),
      'Deciphering the Voynich Manuscript — Surviving Folios Only (DAI Anchor Method)')
    o,allo=extract(pin(args.sources/'october.html','October primary HTTP capture'),
      'Deciphering the Voynich Manuscript: The DAI Anchor Method')
    assert jo==j and sha(j.encode())==pins['June HTMLParser decoded main body'][0]
    assert sha(o.encode())==pins['October HTMLParser decoded main body'][0]
    jj=j.splitlines(); oo=o.splitlines()
    assert 'Date: June 2025' in jj and 'October 2025' in oo
    a,b=j.split('Appendix: Missing Folios',1)
    miss=tuple(sorted(int(x)for x in re.findall(r'\bF(\d{1,3})\b',b)))
    # Each visible folio heading is separated; reject mismatched groups by
    # making heading an explicit record boundary, not searching related divs.
    raw=re.split(r'(?m)^Folio\s+(\d{1,3}[rv]\d*)\s*\n',a)
    rows={}
    for f,record in zip(raw[1::2],raw[2::2],strict=True):
        seq=[]
        for field in ['Glyphs','Translation','Illustration']:
            vals=re.findall(r'(?m)^'+field+r': *([^\r\n]+)',record)
            assert len(vals)==1
            seq.append(' '.join(vals[0].split()))
        glyphs=tuple(seq[0].split(' - ')); assert len(glyphs)==4 and all(w.isalpha() for w in glyphs)
        assert f'f{f}' not in rows
        rows[f'f{f}']=(glyphs,seq[1],seq[2])
    assert list(rows)==display['all_listed_folios']
    assert [list(rows)[:20],len({x[0]for x in rows.values()}),len({x[1:]for x in rows.values()})]==[
        display['cohort_first_20'],display['display_metadata']['distinct_glyph_tuples'],
        display['display_metadata']['distinct_translation_and_description_pairs']]
    assert 'Incomplete semantic mapping' in o and not re.search(r'(?m)^Appendix',o)
    assert sha(o.encode()) in [sha(b.encode())for b in allj] # related pane must not be added to June body
    assert not set(map(folio,rows)).intersection(miss)
    q=Counter(x[1:]for x in rows.values())
    assert sorted(q.values(),reverse=True)==display['display_metadata']['translation_output_multiplicities']
    return rows,miss,{'June_display_body_divs':len(allj),'October_body_divs':len(allo),
        'October_body_repeats_as_related_June_content':True,
        'June_body_titles_and_appendix_source_lines':[
            jj.index('Date: June 2025')+1,jj.index('Appendix: Missing Folios')+1],
        'October_local_discussion_source_lines':[i for i,s in enumerate(oo,1)if re.match(r'Folio (1r|68r):',s)],
        'October_semantic_limit_source_line':next(i for i,s in enumerate(oo,1)if 'Incomplete semantic mapping'in s),
        'October_explicit_semantic_limit_not_treated_as_June_retraction':True,
        'June_display_rows':len(rows),'glyphs_first_dai':sum(x[0][0]=='dai'for x in rows.values()),
        'distinct_glyph_sequences':len({x[0]for x in rows.values()}),
        'distinct_prose_illustration_pairs':len(q),
        'appendix_missing_numbers':miss}
F=re.compile(r'^f([0-9]+)[rv][0-9]*$')
W=re.compile(r'[a-z]+')
def parse(path,key):
    b=pin(path,key)
    data={};record=defaultdict(list)
    for line in b.decode('utf-8').splitlines():
        if not line.startswith('<')or '>'not in line:continue
        lead,_,text=line[1:].partition('>')
        if F.fullmatch(lead):
            data[lead]=dict(re.findall(r'\$(\w)=([^ <>]+)',text))
            continue
        location,sep,reg=lead.partition(',')
        name,mark,n=location.partition('.')
        if (not sep or not mark or name not in data or not n.isdecimal() 
              or len(reg)!=3 or reg[0]=='!' or not reg[1].isupper()):continue
        pieces=[re.sub(r'<![^>]*>|<[$%]>|<@[^>]*>','',s).strip()
                       for s in re.split(r'<[-~]>',text)]
        record[name].append((int(n),reg[1:],pieces))
    return data,record

def groups(pieces,mode):
    for s in pieces:
        if mode=='comma_split':s=s.replace(',','.')
        elif mode=='comma_join':s=s.replace(',','')
        yield [w if W.fullmatch(w) else ''for w in s.split('.')]

def count(stream,mode,view):
    counts=Counter(tokens=0,exact=0,embedded=0,including_exact=0,instances=0,prefix=0,daiin=0,cross_one=0)
    events=[]
    for no,k,g in stream:
        if view=='P0' and k!='P0':continue
        for seg,ww in enumerate(groups(g,mode),1):
            cur=Counter(x for x in ww if x)
            cue={w:cur[w]for w in cur if 'dai' in w}
            counts['tokens']+=sum(cur.values())
            counts['exact']+=cue.get('dai',0)
            counts['including_exact']+=sum(cue.values())
            counts['embedded']+=sum(cue.values())-cue.get('dai',0)
            counts['instances']+=sum(w.count('dai')*n for w,n in cue.items())
            counts['prefix']+=sum(n for w,n in cue.items()if w.startswith('dai'))
            counts['daiin']+=cue.get('daiin',0)
            events.extend([no,k,seg,pos,w]for pos,w in enumerate(ww,1)if w in cue)
            counts['cross_one']+=sum(any(w.endswith(a)and v.startswith(b)for a,b in [('d','ai'),('da','i')])
                for w,v in zip(ww[:-1],ww[1:])if w and v and 'dai'not in w and 'dai'not in v)
    return counts,events

def transcript(edition,path,listed,missing):
    header,record=parse(path,path.name)
    fo={folio(x)for x in header}
    Fmissing=sorted(set(range(1,117))-fo)
    assert Fmissing==list(missing),Fmissing
    assert sorted(fo-set(map(folio,listed)))==[14]
    target=list(listed)[:20]
    mate=[z[:-1]+('r'if z[-1]=='v'else 'v')for z in target]
    output={}
    for mode in ('strict','comma_split','comma_join'):
        for view in ('all','P0'):
            source={f:count(x,mode,view)for f,x in record.items()}
            source={f:(z,locs)for f,(z,locs)in source.items()if z['tokens']}
            expected=out[edition]['scored'][mode][view]
            runs={}
            for n,q in [('display_first_20',target),('paired_opposite_20',mate),('all_101_display',listed),('all_available',source)]:
                keys=[f for f in q if f in source]
                stats=[source[f][0] for f in keys]
                by_panels={k:sum(z[k]>0 for z in stats)for k in ('exact','embedded','including_exact','daiin','prefix','cross_one')}
                by_token={k:sum(z[k] for z in stats)for k in ('tokens','exact','embedded','including_exact','instances','daiin','prefix','cross_one')}
                if n in expected:
                    e=expected[n];assert len(keys)==e['available_populated']
                    assert by_panels['exact']==e['strict_exact_dai'] and by_panels['including_exact']==e['dai_anywhere']
                    assert by_panels['daiin']==e['daiin_exact'] and by_panels['cross_one']==e['across_one_space_only']
                elif mode=='strict':
                    e=out[edition]['unstratified_fixed_corpus_totals'][view]
                    assert by_panels['exact']==e['panels_with_exact_dai'] and by_panels['including_exact']==e['panels_with_dai']
                    assert by_panels['daiin']==e['panels_with_exact_daiin'] and len(keys)==e['available_panels']
                runs[n]=dict(available=len(keys),panel_counts=by_panels,token_counts=by_token)
            if mode=='strict':
                runs['key_pages']={}
                for f,w in expected['key_pages'].items():
                    z,locs=count(record.get(f,()),mode,view)
                    assert locs==w['diagnostic_hits']
                    assert z['tokens']==w['metrics']['tokens']
                    if f.startswith('f68r')or f=='f1r':runs['key_pages'][f]=z
                if view=='P0':
                    rates={}
                    for c,h,tag in [('ALL','ALL','H'),('ALL','ALL','S'),('B','3','H'),('B','3','S')]:
                        key=f'{tag}/{c}/{h}'
                        cand=[z for f,(z,_)in source.items()if header[f].get('I')==tag
                                    and (c=='ALL'or header[f].get('L')==c) and (h=='ALL'or header[f].get('H')==h)]
                        rates[key]=[len(cand),sum(x['tokens']for x in cand),sum(x['including_exact']for x in cand),sum(x['daiin']for x in cand)]
                        rs=out[edition]['positional_sections_strict_p0'][key]
                        assert rates[key]==[rs['pages'],rs['tokens'],rs['daiin_vs_other_family']['dai_anywhere'],rs['daiin_vs_other_family']['daiin_exact']]
                    runs['H_S_rates_pages_tokens_dai_daiin']=rates
            output[mode+'/'+view]=runs
    return output

def geometry():
    base={k:pin(args.sources/(k.split()[0]+'.jpg'),k)for k in ('f1r','f2v','f3r','f4v','f7r','f68r combined','f69v combined','f75r')}
    book=Image.new('RGB',(1200,916),'white')
    draw=ImageDraw.Draw(book); font=ImageFont.truetype('DejaVuSans.ttf',20)
    bd=[]
    for i,q in enumerate(boxes):
        f=q['physical'];k=f+' combined'if f=='f69v'else f
        im=Image.open(BytesIO(base[k]));size=im.size
        if q['photo_crop_xyxy']!='full':im=im.crop(tuple(map(int,q['photo_crop_xyxy'].split(','))))
        im.thumbnail((278,398),Image.Resampling.LANCZOS)
        v=(i%4)*300; h=(i//4)*458
        book.paste(im,(v+(300-im.width)//2,h+30))
        draw.text((v+123,h+5),q['anon'],fill=(19,22,88),font=font)
        bd.append([f,size,q['photo_crop_xyxy'],q['second_reader']])
    b=BytesIO();book.save(b,format='PNG')
    orig=pin(args.sources/'anon.png','anonymous geometry plate')
    # If Pillow's PNG version combines chunks differently, verify exact pixels, not the re-encode's metadata.
    old=Image.open(BytesIO(orig)).convert('RGB')
    assert old.size==book.size and old.tobytes()==book.tobytes()
    return {'source_photo_hashes_verified':len(base),'same_plate_pixels':True,
      'same_plate_experimental_png_bytes':b.getvalue()==orig,
      'anonymous_preexisting_readers_in_this_audit':1,'new_blind_readers_in_this_audit':0,
      'plate_leaf_crop_and_prior_assessment':bd}

if __name__=='__main__':
    rows,miss,primary=reading()
    paths=[args.root/'ZL3b-n.txt',args.root/'calendar/IT2a-n.txt',args.root/'calendar/RF1b-e.txt']
    results={n:transcript(n,p,rows,miss)for n,p in zip(('ZL','IT','RF'),paths,strict=True)}
    print(json.dumps(dict(display_scope=primary,conditions=results,geometry=geometry()),ensure_ascii=False,sort_keys=True,indent=2))
