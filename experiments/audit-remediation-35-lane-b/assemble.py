"""Construct a text-only record only after all selected replays' artifacts match."""
from pathlib import Path
import csv,gzip,hashlib,json,re,sys
from collections import Counter
work=Path(sys.argv[1]); out=Path(__file__).resolve().parent
cases=json.loads((work/'stage-results.json').read_bytes())
H=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
J=lambda o:json.dumps(o,ensure_ascii=False,sort_keys=True,indent=2)+'\n'
def base(k):return work/k/'experiments'/cases[k]['source']
def expected(path,h):
 assert H(path)==h,(path.name,H(path),h)
 return h
def read(name, fragments=()):
 s=(work/name).read_text()
 for f in fragments:assert f in s,(name,f)
 return {'log_sha256':H(work/name),'observed_markers':list(fragments)}
def compare(k,targets,other):
 return {n:expected(other/n,H(base(k)/n)) for n in targets}
rawp=work/'A085/raw-replay/round3-headings'
rawe=work/'A085/raw-extra/round3-headings'
rawc=work/'A085/color-replay/round3-headings'
rawgeom=compare('A085',['measurements.json.gz'],rawp)|compare('A085',['clearance.json.gz','margins.json.gz'],rawe)|compare('A085',['stars.json'],rawc)
fac=work/'A149/derive/factors.gz'
enc=gzip.decompress(fac.read_bytes())
assert len(enc)==1006553 and len(fac.read_bytes())==54618
assert hashlib.sha256(enc).hexdigest()=='476a7a70bb2159a7b524ade8df17d135c4da5b65471ea44c06f27217d059ac69'
expected(fac,'8a5e1ad67f2930ffb6142909708fbacb0e9e8cc414ed79f57663caa5ee61d67d')
ld=json.loads(enc)
stat=Counter(row['status'] for data in ld.values() for row in data.values())
assert stat=={'short':39,'LZ':88,'freq-whole':14,'freq-cover':39}
cert={'derived_in_empty_copy_without_original_factors_file':True, 'same_archived_upstream_hash':H(fac),'size_gzip':fac.stat().st_size,
      'size_uncompressed':len(enc),'uncompressed_sha256':hashlib.sha256(enc).hexdigest(), 'factors_py': H(base('A149')/'factors.py'),
      'intervals_json':H(base('A149')/'intervals.json'),'factor_checks_json':H(base('A149')/'factor-checks.json'),'source_checks_json':H(base('A149')/'checks.json'),
      'proof_audit_json':H(base('A149')/'proof-audit.json'), 'proof_audit':read('A149.run',['bounds\': 902','covers\': 849','bounds\': 26','maxAny3gramInCovers\': 421','sourceCount\': 476']),
      '18_configurations_each_of_10_texts':stat}
(out/'a149-certificate.json').write_text(J(cert))
p133=work/'A133/raw-list/tx940.response'
assert p133.stat().st_size==2040 and 'Quota exceeded' in p133.read_text()
a=work/'A141.alternate'
alt=[json.loads(s) for s in a.read_text().splitlines()]
assert len(alt)==11 and {tuple(e[2]) for e in alt}=={(160,240)}
tiff='https://drive.google.com/file/d/1J7fq_XWqxcs7-b08SoSyGvSGg9NS1c70/view'
with (out/'supplemental-inputs.tsv').open('w') as f:
 wr=csv.writer(f,delimiter='\t',lineterminator='\n')
 wr.writerow(['id','label','public_source','bytes_or_dimensions','sha256_of_asset','scope_statement'])
 for n,url,dim,h in alt:wr.writerow(['A141',f'Münster catalogue GA 545 サロゲート {n}',url,'x'.join(map(str,dim)),h,'公開縮小表示。Michigan同冊のCanon I/VIの小さい数を新規採点していない。'])
 wr.writerow(['A133','公開 TIFF index, f70v1 TX 940',tiff,'未入手','未入手','公開一覧で確認。HTTP 200 BODY はQuota exceeded HTML 2040B。TIFF bytesを取得・採点せず。'])
 wr.writerow(['A133','公開透過表示 f70v1','https://voynichatlas.com/assets/img/msi/voynich-f70v1-tx.jpg','1446x1600 / 278927 bytes','6d24fa25f3258a76cbd7b1e56e6b7ebc3f0da00766d343aa0cf0d79cccfcb52b','公開TIFFとは別。背側の表示であり、表の軸穴は採点せず。'])
 wr.writerow(['A129','24行目と対応を検討した公刊R2報告','https://www.thevoynich.org/resources/readers/collection/hartlieb_deep_dig_2026-10-01/msi/F1R_24_LETTERS_SECOND_READER_2026-10-03.source.html','HTML側のみ照合','未固定・別版','同撮影データの別分析。中央の字形は一部事前情報への露出あり、左右対応は未決。'])
ev={
'A024':{'fixed_case_gate':json.loads((base('A024')/'result.json').read_bytes())['result'],'replay':read('A024.run2',['same_role_pairs','target_text_tested'])},
'A085':{'replay':read('A085.run',['23 sides','0/42 and 0/56','250/263']),'raw_recreated':rawgeom},
'A129':{'replay':read('A129.confirm',['gate, crop SHA and contrast all matched']), 'secure_glyph_pairs_two_original_readers':0,'other_leaf_test_run':False,'optimistic_coverage':[46,29],'optimistic_full_words':[2,0]},
'A133':{'replay':read('A133.confirm',['source SHA, bleed, projected windows, dimple and MSI geometry all matched']),'scorable_pivot_targets':0,'f70v1_transmission_filename_confirmed':'Voynich_70v1+TX940IR_046_F.tif','blocked_asset_response_sha256':H(p133),'f70v1_raw_image_retrieved':False},
'A137':{'locks_and_original_images':read('A137.confirm',['Both locks and published result verified','Ten Yale photograph SHA hashes exact.']),'transcripts_and_pixel_roi':read('A137.observe',['VT 5207','RF 5385','GC 5367','inkHeightQuartiles']),'image_register':read('A137.run2',['red True 0.067645','unflipped False','green True','blue False','nLow\': 536'])},
'A141':{'replay':read('A141.run2',['Frozen result byte match']),'physical_P0_rank_dd':5,'actual_ivtff_record_dd':'f11v.6','is_standalone_dd':False,'external_same_witness_rows_confirmed':0},
'A145':{'predictors':read('A145.predict',['ReF prediction model and uncompressed ledger exact.','VMS prediction model and uncompressed ledger exact.','1024 {']),'recalculated':read('A145.run',['16148 site types','1024 pairs','R_vs_F -0.027475','867 pairs',"confirmed: {'R_vs_F': False}"])},
'A149':{'derived':read('A149.derive',[H(fac)]),'integer_check':cert['proof_audit'],'certificate_file':'a149-certificate.json'},
'A157':{'alt_transliterations':read('A157.run',['OK: two published images']),'text_and_asset_independent_replay':read('A157.run2',['P89\': 0.6931','L359\': 0.7392','L93\': 0.3273','ZL3b-n.txt other H1 P0 94 72 6506'])}}
assert set(cases)==set(ev)
(out/'verified-results.json').write_text(J({'archive_files_verified':sum(d['archive_files_verified'] for d in cases.values()),
    'previously_omitted_exact_files_recovered':sum(len(d['excluded_exact']) for d in cases.values()),
    'cohort_archive':'d000f39b92bcbe8adba34e9676d1c8616de22814','archive_receipt_snapshot':'e150475e34e5dde77b28dc25e6a00a5dc5b232ba',
    'cases':ev}))
