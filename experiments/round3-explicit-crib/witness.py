#!/usr/bin/env python3
"""Hand transcription + deterministic application. No OCR, no attempt to reconstruct missing letters."""
from pathlib import Path
from word_test import H, D, fetch, shape
from itertools import product
from collections import Counter
import json,re,sys
CRIB=list(zip('vcrdhsm mcnezdhsm rlicrh azdsn hlgznnc ozrht'.split(),'tercium mendacium rogeri bacun iohanne paris'.split()))
STE={}
for inp,out in CRIB:
    assert len(inp)==len(out)
    for a,b in zip(inp,out):assert STE.setdefault(a,b)==b
assert len(STE)==len(set(STE.values()))==16
# Brackets: incompletely differentiated shape. ? = unreadable. | = line break.
# Only selected stretches have readings; explicit etc. are not fed through STE.
A=[
 ('Add.4087 f214v','control','xp214a xp214b',
  '… per shl[m/?] | zm de Dz[n/u]dhz …','shl[m/?]zm dz[n/u]dhz'),
 ('Add.4087 f215r','clear incipit','xp215a','Cum ego Rogerus …',''),
 ('Add.4087 f216r','I','xp216c xp216b xp216c xp216b',
  'Explicit mz[i/r][n/u]sm et | orhmsm m[c/?][n/u]ezdhsm Rli[c/e]rh . azds[n/u] ze hlgz[n/u] [n/u]c¯ oz | rhd〈末筆?〉',
  'mz[i/r][n/u]sm orhmsm m[c/?][n/u]ezdhsm rli[c/e]rh azds[n/u] ze hlgz[n/u][n/u]c ozrhd'),
 ('Add.4087 f218v','II','xp218a xp218b',
  'Explicit mzhst mo[n/u]ezdhsm eiusd¯m vt sup〈上付き〉',
  'mzhst mo[n/u]ezdhsm'),
 ('Add.4087 f230r','III','xp230a xp230b xp230c xp230d',
  'Explicit v[c/e]rdhsm mc[n/u]ezdhsm Rlicrh . | azd . ad frem¯ hlgz[n/u][n/u]c¯ de . ozrht alk〈記号〉',
  'v[c/e]rdhsm mc[n/u]ezdhsm rlicrh azd hlgz[n/u][n/u]c ozrht'),
 ('Sloane 1754 f63r','I','newbold1928.pdf p111 pl.IX top x102:487 y147:208 pt',
  'Explicit mzi | nsm ⁊ orhmsm mcnezdhsm Rlicrh azdsn ze hlgzn | nc¯ ozrhd .',
  'mzinsm orhmsm mcnezdhsm rlicrh azdsn ze hlgznnc ozrhd'),
 ('Sloane 1754 f65r','II','newbold1928.pdf p111 pl.IX bottom x102:487 y492:535 pt',
  'Explicit mz | hst mcnezdhsm eiusde¯ vt sup〈上付き〉 .',
  'mzhst mcnezdhsm'),
 ('Sloane 1754 f75r','III','newbold1928.pdf p111 pl.IX middle x102:487 y285:349 pt',
  'Explicit vcrdhsm mcnez | dhsm Rlicrh azdsn ad frem¯ hlgznnc¯ de oz | rht alk〈記号〉',
  'vcrdhsm mcnezdhsm rlicrh azdsn hlgznnc ozrht'),
]
# Diplomatic tokens from CUDL metadata. A difference is not automatically a cataloguing error.
TEI={'I':'mzrusm orhmsm mcuezdhsm rlierh azdsu ze hlgzununc ozrhd',
     'II':'mzhst mouezdhsm','III':'verdhsm mcuezdhsm rlicrh azd hlgznunc ozrht'}
def alternatives(t):
    return [''.join(z) for z in product(*(v.strip('[]').split('/') for v in re.findall(r'\[[^]]+\]|[a-z?]',t)))]
def decode(t):
    return ''.join(STE.get(c,'?') for c in t)
def probe(t):
    return {v:decode(v) for v in alternatives(t)}
def manuscripts():
    rows=[]
    for ref,bk,area,raw,c in A:
        tokens=c.split()
        record=dict(ref=ref,book=bk,regions=area,manual=raw,cipher_in_order=[probe(t) for t in tokens])
        if bk in ['I','II','III']:
            w=tokens[2 if bk=='I' else 1]
            observed=probe(w)
            record['mendacium']=dict(readings=observed,num_exact=list(observed.values()).count('mendacium'),
                  all_shape_match=all('?' not in v and shape(v) for v in observed),
                  some_shape_match=any('?' not in v and shape(v) for v in observed))
            if ref.startswith('Add.'):
                record['catalogue_selected_joined']={t:decode(t) for t in TEI[bk].split()}
            print(ref,bk,observed)
        rows.append(record)
    assert [r['mendacium']['num_exact'] for r in rows[2:]]==[1,0,1,1,1,1]
    assert all(r['mendacium']['some_shape_match'] for r in rows[2:])
    assert [decode(t) for t in ['orhmsm','mzhst','ozrhd','ozrht']]==['primum','maius','paric','paris']
    return rows
# Trinity R.15.21 f.i verso, as locked in key-note.md.
FX=dict(enumerate('abcdefghilmnopqrstux',1))
M='19 10 09 05 16'
N='12 01 18'
T=M+' / '+N+' 01'
# Fields: phase, source location, image region, roman initial, glyph numbers, omitted/ambiguous, external exact target.
# The "?" tokens are never expanded. Brackets, omitted alphabetic suffixes, and black/red decorative
# nonletters enter notes only. This is a list of local readings, not a page-level OCR corpus.
FOX=[
 ('known','42v','f42v-nat','M',T,'','mulier nata'),
 ('known','55v','f55v-med','','16 05 11 05 04 09 19 11','red centre of lower diagram; single neighboring stroke excluded','remedium'),
 ('near','42r','fox42H','','08 13 11 13 / ? / '+N+' ?','also a large H; intervening signs abbreviated, 9-shaped ending not expanded',''),
 ('near','42r','fox42M','M',M+' / ?','intervening material after first word',''),
 ('additional','36r','fp36i2','I','12 / 08 13 03 / 17 09 07 ? / '+N+' ?','abbrev.; final 9-shaped sign',''),
 ('additional','36v','fp36m','M',T,'','mulier nata'),
 ('additional','38v','fp38h','','08 13 11 13 / '+N+' ?','also a large H; final 9-shaped sign not expanded',''),
 ('additional','38v','fp38m','M',T,'','mulier nata'),
 ('additional','38v','fp38m2','M','19 10 09 13 / ?','fourth sign square-like rather than 05; uncertain',''),
 ('additional','45r','fp45i','I','12 / 08 13 03 / 17 09 07 12 13 / '+N+' ?','final 9-shaped sign',''),
 ('additional','45r','fp45c','?',M+' / '+N+' ?','red paragraph-like sign and an abbreviation, not a secure M',''),
 ('additional','45v','fp45m','M',T,'line break after 09','mulier nata'),
 ('additional','48r','fp48m0','?',T,'small pale possible m, space without decorated initial; line break after 09',''),
 ('additional','48v','fp48m','M',M+' / '+N+' ?','abbreviated end',''),
 ('discovery','45r','fp45i2','I','12 / 17 03 13 16 14 09 13 / '+N+' ?','final 9-shaped sign',''),
 ('discovery','48r','fp48i','I','12 / 07 05 11 09 12 09 ? / '+N+' 19 17','small stroke after 09 not expanded',''),
 ('sign check','48r','s48rn','N','01 18 ? / 09 12 / 08 13 03 / 17 09 ?','neighbor of Gemini; absent sign name',''),
 ('sign check','51r','s51rh','H','13 11 13 / 09 ? / 08 13 03 / 17 09 07 ? / '+N+' ?','intervening phrase; no sign name',''),
 ('sign check','51r','s51rm','M',M+' / '+N+' ?','abbreviated end',''),
 ('sign check','51v','s51vq','?','19 09 / '+N+' 19 17 / ? / 09 ? / 08 13 03 / 17 ?','large Q?; word order differs',''),
 ('sign check','51v','s51vm','M',M+' / '+N+' ?','abbreviated end','')
]
def fox():
    rows=[]
    for phase,loc,area,initial,nums,note,expected in FOX:
        body=''.join((' ' if q=='/' else '?' if q=='?' else FX[int(q)]) for q in nums.split())
        decoded=initial.lower()+body
        if expected:assert decoded==expected,(loc,decoded,expected)
        rows.append(dict(phase=phase,leaf=loc,area=area+'.jpg',roman_initial=initial,
            cipher=nums,dec=decoded,note=note,exact_target=expected or None))
    primary=['%d%s'%(p,d) for p in (32,36,38,45,48) for d in 'rv']
    complete=[r for r in rows if r['phase']=='additional' and r['exact_target']]
    assert [r['leaf'] for r in complete]==['36v','38v','45v']
    print('Mulier nata, mixed-case hits:',[r['leaf'] for r in complete])
    return dict(key=FX,partial_transcriptions=rows,
        forecast={'pages_examined':primary,'strict_hits':[r['leaf'] for r in complete],'all_cipher_confirmed':[]},
        sign_forecast={'pages_examined':['49r','49v','50r','51r','51v','52r','52v'],
        'strict_hits':[],'method':'manual survey of visible headings; not a proof of absence'})
def main():
    refs=json.loads((H/'sources.json').read_text())
    for row in FOX:assert row[2]+'.jpg' in refs
    for ref,bk,area,raw,c in A:
        if ref.startswith('Add.'):
            for name in area.split():assert name+'.jpg' in refs
    if '--verify' in sys.argv or '--fetch' in sys.argv:
        for f,item in refs.items():
            got=fetch(f,item['url'])
            if got!=item:print('SOURCE CHANGED; compare manually',f,got)
    result={'Steele':{'fixed':CRIB,'key':STE,'sources':manuscripts()},'Foxton':fox()}
    (H/'readings.json').write_text(json.dumps(result,ensure_ascii=False,indent=1)+'\n')
if __name__=='__main__':main()

