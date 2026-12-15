"""Small independent checks. Source-base variant sensitivity deliberately limited
to the attested f73v terminal token reading. No enumerating invented spelling."""
from stations import *
from key import h12
def main():
    z2=zipfile.ZipFile(src/'m30kb2.zip');F=key(z2)
    db=sqlite3.connect(':memory:');db.deserialize(zipfile.ZipFile(src/'m30kb4.zip').read('translation/voynich_v20_corpus.db'))
    db.execute('PRAGMA trusted_schema=OFF');db.execute('PRAGMA query_only=ON')
    R={'S12_and_f73v_end':{v:[h12(v),F(v)] for v in ['yfain','yfaiin','yfaiiny']}}
    D=json.load(open('stations.json'))
    dist={}
    for term in [K,T,A]:
        sec=dict(db.execute('select section,count(*) from tokens where decoded_v17=? group by section order by section',(term,)))
        spell=dict(db.execute('select eva,count(*) from tokens where decoded_v17=? group by eva order by eva',(term,)))
        assert sum(sec.values())==D['occurrence']['db17']['all']['counts'][term]==sum(spell.values())
        dist[term]={'section':sec,'distinct_eva':len(spell),'total':sum(sec.values())}
    R['db17_counts']=dist
    # Alias positions: SQL count using self-join constrained by unit.
    rows=db.execute('''select a.folio,a.paragraph,a.line_no,a.position from tokens a join tokens b
        on a.folio=b.folio and a.line_no=b.line_no and a.paragraph=b.paragraph and b.position=a.position+1
        where a.decoded_v17=? and b.decoded_v17=? order by a.folio,a.paragraph,a.line_no,a.position''',(K,T)).fetchall()
    R['db17_KT_self_join']=rows
    assert len(rows)==D['occurrence']['db17']['all']['both']['KT']==2
    assert db.execute('''select count(*) from tokens a join tokens b
        on a.folio=b.folio and a.line_no=b.line_no and a.paragraph=b.paragraph and b.position=a.position+1
        where a.decoded_v17=? and b.decoded_v17=?''',(T,K)).fetchone()[0]==0
    db.close()
    forms=['acena','kuda','tusa','assayuja','kattikā','kattika','phussa']
    dpd=zipfile.ZipFile(src/'m30dp.zip').read('dpd.txt').decode().splitlines()
    lex=set(x.strip().lower()for x in z2.read('data/sinhala_dictionary.txt').decode().splitlines())
    R['lexicon_exact_headword_counts']={w:{'DPD':sum(bool(re.match('^'+re.escape(w)+r'(?:\s+[\d.]+)?,',x))for x in dpd),'archive_Sinhala_member':w in lex}for w in forms}
    print(dist,R['lexicon_exact_headword_counts'])
    Path('check.json').write_text(json.dumps(R,indent=1,ensure_ascii=False)+'\n')
if __name__=='__main__':main()
