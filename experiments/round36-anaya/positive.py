#!/usr/bin/env python3
"""Authentic abbreviation labels; synthetic null-wrapper and length-preserving placebo.
No claim that the added signs represent a historical method or a unique decipherment."""
from check import *
from zipfile import ZipFile
from io import BytesIO
import unicodedata,openpyxl
def fold(x):
    return re.sub('[^a-z]','',unicodedata.normalize('NFKD',str(x).lower()))
def enc(s):
    return 'qo'+'o'.join(s)+'y'
def result():
    n='../voy_marginal/m25capp.zip'
    f=Path(os.environ.get('ANAYA_CAP',root/n))
    assert sha256(f.read_bytes()).hexdigest()==checked[n]
    with ZipFile(f) as z:
        d=openpyxl.load_workbook(BytesIO(z.read('cappelli.xlsx')),read_only=True)
        t=d['Sheet1'].iter_rows(values_only=True)
        assert next(t)[:7]==('id','page_id','characters','transcription','category','period','language')
        rows=[tuple(r[:7])for r in t]
        pix={i:sha256(z.read('img_abbr/'+str(i)+'.jpg')).hexdigest()for i in [5468,6074,6092,6307]}
    latin=[r for r in rows if r[6]=='latin']
    dd=[r for r in latin if fold(r[2])=='dd']
    dlex=[r for r in latin if str(r[2]).lower()=='dd']
    duo=[r for r in latin if re.search(r'\b(duo|de[\s-]*deca)\b',str(r[3]).lower())]
    same=[r[0]for r in dd if r in duo]
    # Literal alphabetic 1–3 chars from a restricted subset of basic EVA. No o in a core.
    # A period field mentioning XV suffices for a mechanical control and is not a date estimate.
    src=[(r[0],r[2].lower()) for r in latin if r[5] and re.search(r'(?<![IVXL])XV(?![IVXL])',str(r[5]))
                and re.fullmatch('[acdefghiklmnpqrstxy]{1,3}',str(r[2]).lower())]
    def trial(items):
        ws=[enc(s)for i,s in items]
        assert all(remove_nulls(w)==s for w,(i,s)in zip(ws,items))
        out={}
        for shift in range(1,4):
            # Check the first three nonidentity left rotations if available (widths 4, 6, 8).
            wlabels=[(w[shift:]+w[:shift],s)for w,(i,s)in zip(ws,items)if shift<len(w)]
            out[shift]={'n':len(wlabels),'both':sum(w.startswith('q')and w.endswith('y')for w,s in wlabels),
                        'same_payload':sum(remove_nulls(w)==s for w,s in wlabels)}
        return dict(source_rows=len(items),source_types=len(set(s for i,s in items)),
                    planted_markers=counts(ws,'qdyo'),exact=sum(remove_nulls(w)==s for w,(i,s)in zip(ws,items)),
                    rotations=out,first_examples=[[i,s,w]for (i,s),w in zip(items[:4],ws)])
    planted=trial(src)
    assert enc('dd')=='qodody' and (6092,'dd')in src
    assert all(remove_nulls(s)=='dd' for s in ('qodody','dd','ddy','dody'))
    return dict(rows=len(rows),rows_latin=len(latin),dd_literal_latin=[r[0]for r in dlex],dd_folded_latin=[r[0]for r in dd],
                expansions_duo_or_dedeca=[r[0]for r in duo],dd_matching_those=same,controlled_shorthand=planted,
                check_ids=[r for r in latin if r[0] in pix],image_sha=pix)
if __name__=='__main__':
    print(json.dumps(result(),ensure_ascii=False,indent=1,sort_keys=True))
