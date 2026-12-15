"""Independent rank projection and a necessary-and-sufficient suffix check."""
from locations import *
from collections import Counter
import subprocess
BKEY={**A,'s':'B'}
CIT='https://www.sttmedia.com/characterfrequency-latin'
def latin():
    dat=checked(C/'a40_stt.html','afd51b565eeb44d91c1ae3a84faf0a8a2df3aed7175a2cf02a34f061737961cd')
    col=[[c.text_content() for c in r.xpath('./td')] for r in html.fromstring(dat).xpath('//table')[1].xpath('.//tr') if r.xpath('./td')]
    col=[r for r in col if len(r)==2 and len(r[0])==1]
    assert len(col)==24 and col[14]==['B','1.58 %'] and col[13][0]=='D' and col[15][0]=='Q'
    assert [x[0] for x in col[:14]]==[row[1] for row in TABLE]
    dif=[i+1 for i,(a,b) in enumerate(zip(TABLE,col)) if a[3]!=b[1].split()[0]]
    p=C/'a39_href.pdf'
    checked(p,'b7306f6822a13342de47472a5928ea89cf22a5c82fed9d59b8e541927b8a6608')
    buf=subprocess.check_output(['pdftotext','-layout','-f','44','-l','45',str(p),'-']).decode()
    rows=re.findall(r'(?m)^\s*\S+\s+\d+\.\d+%\s+([a-z])\s+(\d+\.\d+)%',buf)
    assert rows[14]==('b','1.58') and rows[12][0]=='o' and len(rows)>=20
    return {'all_14_rank_letters_match_STT':True,'percent_differences_at_ranks':dif,
            'mixed_latin_STT_Hu_rank15':'B','hu13_differs_from_both':True}
def ranked(f,policy):
    # Independent implementation. Exclude all panels of both cited faces.
    tally=Counter(); words=0
    for loc,typ,s in lines(f):
        if loc.split('.')[0] in ('f57v','f68v1','f68v2','f68v3'):continue
        if policy=='p0' and typ!='P0' or policy=='p-all' and not typ.startswith('P'):continue
        for w in splitwords(s):
            if not (w.isalpha() and w.isascii() and w.islower()):continue
            words+=1
            tally.update({'ckh':'k','cth':'t'}.get(x,x) for x in split(w))
    ranked=sorted(tally.items(),key=lambda k:(-k[1],k[0]))
    # Compare to the independently frozen unseen-locus rank calculation.
    fixed=json.loads(checked(P/'oneil_counts.json','f174ab36566a51f6088211bda192c42ebaf2ff27d3c34f50358e01536b19b499'))
    ref=fixed[f]['results'][policy]
    assert words==ref['words'] and dict(ranked)==dict(ref['counts']),(words,ref['words'])
    assert len(set(x for a,x in ranked[:16]))==16
    seq=[a for a,b in ranked[:15]]
    printed=[row[0].split('/')[0] for row in TABLE]
    latinseq=[row[1] for row in TABLE]+['B']
    assert set(seq[:14])==set(printed) and seq[14]=='s'
    same=[i+1 for i,u in enumerate(printed) if seq[i]==u]
    key=dict(zip(seq,latinseq));key.update(ckh=key['k'],cth=key['t'])
    pred={s:evalword(s,key=key) for s in ('dairol','dairal','oteoys','oteoyr')}
    return {'words':words,'units':sum(tally.values()),'published_same_ranks':same,
            'unseen_rank15':ranked[14],'rank_key_projection':pred,'top_15_eva':seq}
def occurrences(f,mode):
    prof={lambda_:Counter() for lambda_ in ('all','P','f68v2','f68v2_Ro')}
    special=defaultdict(list); radial=[]
    for loc,typ,s in lines(f):
        fol=loc.split('.')[0]
        for ix,w in enumerate(splitwords(s,mode),1):
            if not re.fullmatch(r'[a-z]+',w):continue
            out=evalword(w,key=BKEY)
            u=split(w)
            ends=(u[-2:]==('y','s'))
            contains=sum((x,y)==('y','s') for x,y in zip(u,u[1:]))
            if out is not None:
                assert out.count('NOVEMB')==contains
                assert out.endswith('NOVEMB')==ends
                assert out.count('QUATTUOR')==u.count('q')
                assert out.count('NOVEM')==u.count('y')
                assert out.count('OCTO')==u.count('d')
            if out in (ONE,TWO) or ends:
                special['suffix_or_full'].append([loc,ix,w,out])
            if fol=='f68v2' and typ=='Ro': radial.append([loc,ix,w,out])
            for tag,c in prof.items():
                if (tag=='P' and not typ.startswith('P')) or (tag.startswith('f68v2') and fol!='f68v2') or (tag.endswith('Ro') and typ!='Ro'):continue
                c['words']+=1;c['terminal_ys']+=int(ends);c['any_unit_ys']+=int(contains>0);c['raw_ys']+=int('ys' in w)
                if out is None:continue
                c['fully_mapped']+=1;c['fully_terminal_NOVEMB']+=int(ends);c['fully_any_NOVEMB']+=int(contains>0)
                c['out_is_full_IPUINOVEMB']+=int(out==TWO);c['out_is_full_OCTOESOIC']+=int(out==ONE)
                for t in ('NOVEM','OCTO','QUATTUOR'):c['mapped_any_'+t]+=int(t in out)
    return dict(profiles=prof,radial=radial,form_locations=special)
def confirm_short():
    # Whole token NOVEMB iff ys; in a longer word, NOVEMB must consume the
    # whole y rule (the only V) and the entire new s emission (only B).
    assert inverse('NOVEMB',p='free',key=BKEY)==['ys']
    assert evalword('ysh',key=BKEY)=='NOVEMM' and 'NOVEMB' not in evalword('ysh',key=BKEY)
    n=0
    for k in range(1,5):
        for t in product(BKEY,repeat=k):
            if split(''.join(t))!=t:continue
            out=evalword(''.join(t),key=BKEY)
            assert (('NOVEMB' in out) == any((x,y)==('y','s') for x,y in zip(t,t[1:])))
            n+=1
    return n
if __name__=='__main__':
    data={'latin':latin(),'short_chain_tests':confirm_short()}
    for f in FILES:
        data[f]={'rank':{p:ranked(f,p) for p in ('p0','p-all','all')},
                 'extended_key':{m:occurrences(f,m) for m in ('split','join')}}
    print(json.dumps(data,indent=2))
