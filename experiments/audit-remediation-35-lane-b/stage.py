from pathlib import Path
import sys,json,subprocess,hashlib,shutil,os
base=Path(sys.argv[1]);work=Path(sys.argv[2]);git=base/'voynich-decipherment-git';local=base/'voynich-decipherment'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def gitexec(*a):return subprocess.check_output(['git','-C',str(git),*a])
wants={ 'A024': {'START','../round5-face-repeat/triples.py'},
    'A085':{'clearance.json.gz','margins.json.gz','measurements.json.gz'},
    'A137':{'LOCK','LOCK-RECTO'},
    'A145':{'BASELINE','BEFORE-INK','outcomes.jsonl.gz','ref-prediction.jsonl.gz','vo-prediction.jsonl.gz'},
    'A149':{'factors.gz'},'A157':{'START'}}
baseline_paths=['audit-structure/AUDIT.tsv','audit-voynich-max-language/reviews.tsv','audit-voynich-max-text/audit.tsv','audit-voynich-max-validation/findings.tsv']
table_lock='d000f39b92bcbe8adba34e9676d1c8616de22814'
requests=dict(line.split(None,1)for line in (work/'cases.tsv').read_text().splitlines())
frozen_rows={}
for name in baseline_paths:
 data=gitexec('show',f'{table_lock}:experiments/{name}').decode()
 for line in data.splitlines()[1:]:
  if line.split('\t',1)[0] in requests:
   tag,*values=line.split('\t')
   assert tag not in frozen_rows and values[0]==requests[tag].split()[0]
   frozen_rows[tag]=dict(table=name,row=line)
assert frozen_rows.keys()==requests.keys()
report={}
for k,v in requests.items():
 name,commit,digest=v.split()
 archive=work/k/'experiments'/name
 archive.mkdir(parents=True)
 prefix=f'experiments/{name}/'
 files=gitexec('ls-tree','-r','--name-only',commit,'--',prefix).decode().splitlines()
 for f in files:
  dest=archive/f[len(prefix):];dest.parent.mkdir(exist_ok=True,parents=True)
  dest.write_bytes(gitexec('show',f'{commit}:{f}'))
 assert sha(archive/'SHA256SUMS')==digest,(k,sha(archive/'SHA256SUMS'))
 archive_names={line.split(maxsplit=1)[1]:line.split(maxsplit=1)[0]for line in (archive/'SHA256SUMS').read_text().splitlines()}
 assert all(sha(archive/n)==h for n,h in archive_names.items())
 extras={}
 upstream=archive/'UPSTREAM-SHA256SUMS.txt'
 if upstream.is_file():
  for line in upstream.read_text().splitlines():
   h,n=line.split(maxsplit=1)
   n=n.strip()
   if n not in wants.get(k,set()):continue
   old=archive/n; supply=local/name/n
   assert not old.exists() and sha(supply)==h,(k,n,h)
   old.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(supply,old)
   assert sha(old)==h
   extras[n]=h
 assert extras.keys()==wants.get(k,set()),(k,extras.keys(),wants.get(k,set()))
 rep=dict(source=name,archived=commit,archive_hash=digest,archive_files_verified=len(archive_names),excluded_exact=extras,initial=frozen_rows[k])
 report[k]=rep
(work/'stage-results.json').write_text(json.dumps(report,sort_keys=True,indent=2,ensure_ascii=False)+'\n')
for k,r in report.items():print(k,r['archive_files_verified'],r['excluded_exact'].keys())
