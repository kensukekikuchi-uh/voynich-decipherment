from verify_snapshot import *
w={'A025':['LOCK','LOCK2','LOCK3','LOCK4','LOCK5'],'A037':['START','SECONDARY-START'],
 'A041':['START'],'A049':['START','READER-START'],'A069':['LOCK'],'A073':['LOCK','LOCK2'],
 'A085':['clearance.json.gz','margins.json.gz','measurements.json.gz'],
 'A137':['LOCK','LOCK-RECTO'],'A145':['BASELINE','BEFORE-INK','outcomes.jsonl.gz','ref-prediction.jsonl.gz','vo-prediction.jsonl.gz'],
 'A149':['factors.gz'],'A157':['START']}
print('id\tfile\tsha256_from_upstream_manifest\tpinned_git_contains_file\tlocal_content_matches')
for q in Q:
 if q['id'] not in w:continue
 # Ignore pinned cross-folder dependencies here: the audit only inventories omitted local files.
 upstream={f:h for h,f in (row.split(maxsplit=1)for row in get(q,'UPSTREAM-SHA256SUMS.txt').decode().splitlines()if row.strip())if f in w[q['id']]}
 assert all(re.fullmatch('[0-9a-f]{64}',h)for h in upstream.values())
 listed=[p.decode().removeprefix(path(q)+'/')for p in git('ls-tree','-z','-r','--name-only',q['archive_commit'],'--',path(q)).split(b'\0')if p]
 for f in w[q['id']]:
  assert f not in listed and f in upstream and f in k(q,'IMPORT.md')
  n=SRC/q['experiment']/f
  print(q['id'],f,upstream[f],'no',str(n.is_file() and sha(n.read_bytes())==upstream[f]).lower(),sep='\t')

