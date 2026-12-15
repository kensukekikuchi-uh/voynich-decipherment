#!/usr/bin/env python3
"""Confirm the fixed 43 records have valid dispositions and artifact identities."""
from collections import Counter
from pathlib import Path
import csv,re
R=Path(__file__).resolve().parent
def pull(f):return list(csv.DictReader((R/f).open(),delimiter='\t'))
a=pull('audit.tsv');b=pull('replays.tsv');c=pull('missing-files.tsv');q=pull('baseline.tsv')
ah={x['id']:x for x in a}
assert [v['id'] for v in a]==[v['id'] for v in b]==[v['id'] for v in q] and len(ah)==43
assert Counter(x['判定'] for x in a)=={'重大な漏れなし':39,'要再検証':2,'資料不足・ブロック':2}
fields=('experiment','baseline','archive_commit','manifest_sha256')
for x,y in zip(a,q):
    assert all(x[k]==y[k] for k in fields)
    assert re.fullmatch('[0-9a-f]{64}',x['manifest_sha256'])
    assert re.fullmatch('[0-9a-f]{64}',x['original_manifest_sha256'])
    assert bool(re.fullmatch('[0-9a-f]{40}',x['archive_commit']))==(x['baseline']=='archived')
    assert all(x[k] for k in ['原典・固定対象','検査したこと・根拠','留保・訂正・次に必要なこと'])
assert sum(x['baseline']=='archived' for x in a)==41
assert sum(int(x['git_verified']) for x in a)==600
assert sum(int(x['original_verified']) for x in a)==661
assert sum(int(x['original_unavailable']) for x in a)==0
assert len(c)==40 and len({x['id'] for x in c})==17
assert Counter(x['復元元'] for x in c)=={'同一コミット内の兄弟フォルダ':4,'元の局所凍結':36}
assert all(x['id'] in ah and re.fullmatch('[0-9a-f]{64}',x['sha256']) for x in c)
print('OK: 43 fixed IDs, 41 archived commits, 2 frozen-local baselines, 39/2/2 dispositions, 40 supplemental references.')

