import sys,pathlib,csv,collections,hashlib,re,os,subprocess,json
from pathlib import Path as P
BASE=P(__file__).resolve().parent
SRC=P(sys.argv[2])
REPO=P(sys.argv[1])
Q=list(csv.DictReader((BASE/'scope.tsv').open(encoding='utf-8',newline=''),delimiter='\t'))
def git(*args):
 return subprocess.check_output(['git','-C',str(REPO),*args],env=dict(os.environ,GIT_NO_LAZY_FETCH='1',GIT_OPTIONAL_LOCKS='0'))
def path(q,f=''):
 return 'experiments/'+q['experiment']+('/'+f if f else '')
def get(q,f):
 assert not P(f).is_absolute() and '..' not in P(f).parts
 if q['baseline']=='archived':
  return git('show',q['archive_commit']+':'+path(q,f))
 assert q['baseline']=='frozen-local' and q['archive_commit']=='-'
 return (SRC/q['experiment']/f).read_bytes()
def k(q,f):return get(q,f).decode('utf-8')
def sha(raw):return hashlib.sha256(raw).hexdigest()
def manifest(raw):
 for row in raw.decode('utf-8').splitlines():
  if not row.strip():continue
  h,f=row.split(maxsplit=1);f=f.lstrip('*').removeprefix('./')
  assert re.fullmatch('[0-9a-f]{64}',h)
  assert f and not P(f).is_absolute() and '\\' not in f and '..' not in P(f).parts
  yield h,f
def verify():
 a=list(csv.DictReader((BASE/'AUDIT.tsv').open(encoding='utf-8',newline=''),delimiter='\t'))
 s=collections.Counter(y['decision']for y in a)
 assert len(Q)==len(a)==44 and len({q['id']for q in Q})==44
 assert all((x[key]==y[key])for x,y in zip(Q,a)for key in ['id','experiment','baseline','archive_commit','manifest_sha256'])
 assert s=={'重大な漏れなし':27,'要再検証':9,'資料不足・ブロック':8}
 total=0
 tsv=csv.DictWriter(sys.stdout,delimiter='\t',lineterminator='\n',
  fieldnames=['id','experiment','baseline','archive_commit','manifest_sha256','listed_files','verified'])
 tsv.writeheader()
 for q in Q:
  b=get(q,'SHA256SUMS');assert sha(b)==q['manifest_sha256'],q['id']
  mf=list(manifest(b));assert len(mf)==len({f for h,f in mf})>0
  for h,f in mf:assert sha(get(q,f))==h,(q['id'],f)
  total+=len(mf)
  tsv.writerow({**{j:q[j]for j in ['id','experiment','baseline','archive_commit','manifest_sha256']},
                'listed_files':len(mf),'verified':len(mf)})
 print('original_manifests=44 manifest_members='+str(total),file=sys.stderr)
if __name__=='__main__':verify()

