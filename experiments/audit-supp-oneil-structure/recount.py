#!/usr/bin/env python3
"""Independent literal key, rank and correction checks for O'Neil R40."""
from collections import Counter
from functools import lru_cache
from pathlib import Path
import hashlib
import json
import re
import subprocess
import sys

from lxml.html import fromstring

SRC=('ZL3b-n.txt','calendar/IT2a-n.txt','calendar/RF1b-er.txt')
KEYROWS="o:I a:E ch:A e:U y:T i:S n:R d:N r:O sh:M l:C k/ckh:L t/cth:P q:D".split()
LETTERS=[r.split(':')[1] for r in KEYROWS]
SIGNS=[r.split(':')[0].split('/')[0] for r in KEYROWS]
KEY={glyph:value for r in KEYROWS for g,value in [r.split(':')] for glyph in g.split('/')}
EXT={**KEY,'s':'B'}
EX={'N':'OCTO','T':'NOVEM','D':'QUATTUOR','C':'100'}
TARGETS=('OCTOESOIC','IPUINOVEMB')
CODE=re.compile(r'c(?:kh|th|h)|sh|[a-z]')
ROW=re.compile(r'<(f(?:Ros|[0-9]+[rv][0-9]*))\.(\d+),.([A-Za-z0-9]+)>\s+(.*)')
CLEAN=re.compile(r'[a-z]+')
TARGET_FACES={'f57v','f68v1','f68v2','f68v3'}
TARGET_LEAVES=frozenset({57,68})

def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()

def ranks(tally):
    return sorted(tally,key=lambda u:(-tally[u],u))

@lru_cache(None)
def scan(w):
    xx=tuple(CODE.findall(w))
    assert ''.join(xx)==w
    return xx

def emissions(c,mode):
    if mode=='free' and c in EX:return [c,EX[c]]
    if mode=='base' or (mode=='forced' and c=='C'):return [c]
    return [EX.get(c,c)]

def match_inverse(target,mode,key):
    # Traverse a trie of output prefixes. Keep complete glyph sequences, not
    # only concatenated spellings: a greedy multi-sign ("sh") may consume a join.
    inv={x:[] for x in set(target)}
    for u,c in key.items():
        for t in emissions(c,mode):
            if t[0] in inv:inv[t[0]].append((t,u))
    @lru_cache(None)
    def suffix(j):
        if j==len(target):return ((),)
        return tuple((u,)+z for t,u in inv[target[j]] if target.startswith(t,j) for z in suffix(j+len(t)))
    return sorted({''.join(a) for a in suffix(0) if scan(''.join(a))==a})

def convert(seq,table,style='forced'):
    if not all(u in table for u in seq):return None
    return ''.join(emissions(table[u],style)[0] for u in seq)

def verify_fixed_key(folder):
    j=json.loads((folder/'inverse.json').read_text())
    res={}
    for m in ('base','forced','numericC','free'):
        data={}
        for w in (*TARGETS,TARGETS[1][:-1],'NOVEMB'):
            a=match_inverse(w,m,KEY)
            b=match_inverse(w,m,EXT)
            assert a==j[m][w]['inverse'] and b==j[m][w]['plus_B_for_s']
            data[w]={'without_new_rule':a,'with_s_to_B':b}
        fam=set()
        unknown=set('abcdefghijklmnopqrstuvwxyz')-set(KEY)
        for i in range(len(TARGETS[1])):
            for pre in match_inverse(TARGETS[1][:i],m,KEY):
                for mark in unknown:
                    if scan(pre+mark)==(*scan(pre),mark):
                        fam.add((pre+mark,TARGETS[1][i:]))
        count=len({w for w,t in fam})
        only=len({w for w,t in fam if t=='B'})
        assert count==j[m]['distinct_inputs_any_suffix'] and only==j[m]['distinct_inputs_B_only']
        data['unassigned_arbitrary_tail_letters']=len(unknown)
        data['distinct_if_arbitrary_emission']=count
        data['distinct_if_just_B']=only
        res[m]=data
    return res

def read_public_docs(docs):
    num=docs/'a40oneil.html'
    html=fromstring(num.read_bytes())
    text=html.xpath('//*[contains(concat(" ",normalize-space(@class)," ")," plain ") and contains(concat(" ",normalize-space(@class)," ")," notranslate ")]')[0].text_content()
    assert hashlib.sha256(text.encode()).hexdigest()=='3e98b272b276d220ac5a17ac9ee0f82346ac7dc8bda3233105f6b50b15eae981'
    bit=text[text.index('Special Value'):text.index('Key innovation:')].splitlines()
    compact=[x.strip() for x in bit if x.strip()][1:]
    published=['%s:%s'%(compact[i],compact[i+3][0]) for i in range(0,len(compact),5)]
    assert published==KEYROWS
    safety=fromstring((docs/'a40_stt.html').read_bytes())
    cells=[[x.text_content().strip() for x in r.xpath('./td')] for r in safety.xpath('//table')[1].xpath('.//tr')]
    relevant=[x for x in cells if len(x)==2 and len(x[0])==1]
    assert [x[0] for x in relevant[:14]]==LETTERS
    assert relevant[14]==['B','1.58 %']
    sheet=subprocess.check_output(['pdftotext','-layout',str(docs/'a39_href.pdf'),'-']).decode()
    pref=sheet.split('\f')
    h=re.findall(r'(?m)^\s*\S+\s+\d+\.\d+%\s+([a-z])\s+(\d+\.\d+)%',pref[43]+'\n'+pref[44])
    assert h[14]==('b','1.58') and h[12]==('o','3.03')
    refs=[i+1 for i,b in enumerate(pref) if '[11] Stefan Trost Media' in b]
    assert len(refs)==1 and 'http://www.sttmedia.com/characterfrequency-latin' in pref[refs[0]-1]
    return {'provenance_hu_same_latin_source_ref_11_pdf_page':refs[0],
            'hu_pdf_appendix_pages':[44,45],'hu_and_stt_rank15':['B','1.58%'],
            'latin_source_is_one_named_source_not_two_independent_samples':True,
            'printed_vs_stt_percent_difference':
                [i//5+1 for i in range(0,len(compact),5) if
                 compact[i+3].split('(')[-1].split('%')[0]!=relevant[i//5][1].split()[0]]}

def lines(p,ros,tilde):
    marker={'<->','<!star>','<!space>','<%>','<$>'}
    if tilde:marker.add('<~>')
    for raw in p.read_text(encoding='utf-8').splitlines():
        h=ROW.fullmatch(raw)
        if h:
            face,n,t,body=h.groups()
            if face=='fRos' and not ros:continue
            yield face,n,t,re.sub(r'<[^<>]*>',lambda x:"|" if x[0] in marker else "",body)

def terms(body,mode):
    if mode=='join':body=body.replace(',','')
    return [w for w in re.split(r'[.,|\s]+',body) if w]

def one_roll(p,ros,tilde,mode,holdout):
    kept={'p0':Counter(),'p-all':Counter(),'all':Counter()}; num=Counter()
    prof={v:Counter() for v in ('all','P','f68v2','f68v2_Ro')}
    possible_points=[]
    mapped=Counter()
    exact_in_target=set()
    for face,n,t,raw in lines(p,ros,tilde):
        at=face+'.'+n
        if holdout=='physical_leaves':
            affected=face!='fRos' and int(re.match(r'f(\d+)',face)[1]) in TARGET_LEAVES
        else:
            affected=face in TARGET_FACES
        for i,w in enumerate(terms(raw,mode),1):
            if not CLEAN.fullmatch(w):continue
            u=scan(w)
            if not affected:
                bins=['all']
                if t.startswith('P'):bins.append('p-all')
                if t=='P0':bins.append('p0')
                for x in bins:
                    kept[x].update({'cth':'t','ckh':'k'}.get(k,k) for k in u);num[x]+=1
            the=convert(u,EXT)
            sy=u[-2:]==('y','s')
            an=any(a==('y','s') for a in zip(u,u[1:]))
            if the is not None:
                assert (the.endswith('NOVEMB'))==sy
                assert ('NOVEMB' in the)==an
            if the in TARGETS or sy:
                possible_points.append((at,i,w,the))
            if face in ('f68v1','f68v2','f68v3') and convert(u,EXT)==TARGETS[1]:
                exact_in_target.add((at,w))
            if at=='f57v.2' or face=='f68v2':
                z='f57v.2' if at=='f57v.2' else face
                mapped[z+'/lowercase']+=1
                mapped[z+'/mapped14']+=int(convert(u,KEY) is not None)
                mapped[z+'/mapped15']+=int(the is not None)
            scopes=['all']
            if t.startswith('P'):scopes.append('P')
            if face=='f68v2':
                scopes.append('f68v2')
                if t=='Ro':scopes.append('f68v2_Ro')
            for scope in scopes:
                c=prof[scope]
                c.update(words=1,terminal_ys=sy,any_unit_ys=an,raw_ys='ys' in w)
                if the is None:continue
                c.update(fully_mapped=1,fully_terminal_NOVEMB=sy,fully_any_NOVEMB=an,
                         out_is_full_IPUINOVEMB=the==TARGETS[1],out_is_full_OCTOESOIC=the==TARGETS[0])
                for term in ('NOVEM','OCTO','QUATTUOR'):c['mapped_any_'+term]+=int(term in the)
    diagnostics={}
    for c,a in kept.items():
        order=ranks(a)
        mix=dict(zip(order[:15],LETTERS+['B']))
        mix.update(ckh=mix['k'],cth=mix['t'])
        diagnostics[c]={'words':num[c],'sorted':order[:16],'fifteenth':[order[14],a[order[14]]],
            'sixteenth':[order[15],a[order[15]]],'rank_positions_equal_printed':[i for i,(t,s) in enumerate(zip(SIGNS,order),1) if t==s],
            'full_empirical_key_outputs':{w:convert(scan(w),mix) for w in ('dairol','dairal','oteoys','oteoyr')}}
    assert exact_in_target=={('f68v2.11','oteoys')}
    return {'ranks':diagnostics,'profiles':prof,'regular_panel':mapped,
            'f68v2_mapped_or_suffix':[x for x in possible_points if x[0].startswith('f68v2.')],
            'full_OCTO_positions':[x[:2] for x in possible_points if x[-1]==TARGETS[0]],
            'full_IPUI_positions':[x[:2] for x in possible_points if x[-1]==TARGETS[1]]}

def main(corpora,docs,photos,folder):
    for f,spec in json.loads((folder/'SOURCES.json').read_text()).items():
        p=(docs if f.startswith('a') else photos if f.endswith('.jpg') else corpora)/f
        assert sha(p)==spec['sha256'],f
    src_counts=json.loads((folder/'rank.json').read_text())
    old_panels=json.loads((folder/'panels.json').read_text())
    out={'exact_inverse':verify_fixed_key(folder),'printed_and_references':read_public_docs(docs),'corpus':{}}
    for f in SRC:
        q={}
        for name,ros,tilde,holdout in [('frozen_numeric',False,False,'faces'),
            ('ivtff_fix_only',False,True,'faces'),('ivtff_plus_rosettes',True,True,'faces'),
            ('plus_exclude_both_sides_57_and_68',True,True,'physical_leaves')]:
            modes={}
            for m in ('split','join'):
                a=one_roll(corpora/f,ros,tilde,m,holdout)
                if name=='frozen_numeric':
                    for k,row in src_counts[f]['extended_key'][m]['profiles'].items():
                        assert row==a['profiles'][k],(f,m,k,row,a['profiles'][k])
                    for z in ('f57v.2','f68v2'):
                        for c in ('regular','mapped14','mapped15'):
                            tag='lowercase' if c=='regular' else c
                            assert a['regular_panel'][z+'/'+tag]==old_panels[f][m][z][c]
                    if m=='split':
                        for k,row in src_counts[f]['rank'].items():
                            a1=a['ranks'][k]
                            assert a1['words']==row['words'] and a1['fifteenth']==row['unseen_rank15']
                            assert a1['sorted'][:15]==row['top_15_eva']
                            assert a1['rank_positions_equal_printed']==row['published_same_ranks']
                            assert a1['full_empirical_key_outputs']==row['rank_key_projection']
                modes[m]=a
            q[name]=modes
        out['corpus'][f]=q
    return out

if __name__=='__main__':
    print(json.dumps(main(*(Path(a) for a in sys.argv[1:5])),indent=2,sort_keys=True))
