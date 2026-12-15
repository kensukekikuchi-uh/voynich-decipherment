from pathlib import Path
import csv, sys, hashlib, subprocess, re

def h(b):return hashlib.sha256(b).hexdigest()
def parse(buf):
 for line in buf.decode('utf-8').splitlines():
  if line:
   m=re.fullmatch(r'([0-9a-f]{64})\s+[ *]?(.+)',line)
   if not m:raise ValueError(line)
   yield m.groups()

def relative_path(s):
 p=Path(s)
 if p.is_absolute() or '..' in p.parts:raise ValueError('unsafe: '+s)
 return p
def relative_for_comparison(name):
 return Path(name).as_posix()
def setup(rows,g,s):
 def git(*args):
  return subprocess.check_output(['git','-C',str(g),*args])
 for line in rows:
  d=line['experiment'];base=line['baseline'];c=line['archive_commit'];prefix='experiments/'+d+'/';manifest=line['manifest_sha256']
  p=s/d
  if base=='archived':
   entry=git('show',c+':'+prefix+'SHA256SUMS')
   git('merge-base','--is-ancestor',c,'HEAD')
  else:
   assert base=='frozen-local';entry=(p/'SHA256SUMS').read_bytes()
  assert h(entry)==manifest,(d,h(entry),manifest)
  listed={v:k for k,v in parse(entry)}
  problems=[];excluded=[];changed=[]
  for k,v in listed.items():
   if base=='archived' and h(git('show',c+':'+prefix+k))!=v:problems.append(k)
   fn=p/relative_path(k)
   if not fn.is_file() or h(fn.read_bytes())!=v:changed.append(k)
  if (p/'SHA256SUMS').is_file():
   upstream=(p/'SHA256SUMS').read_bytes()
   if base=='archived':
    arch_upstream=git('show',c+':'+prefix+'UPSTREAM-SHA256SUMS.txt')
    assert arch_upstream==upstream
   total=0;src_problem=[]
   for k,v in parse(upstream):
    total+=1
    fn=(p/v).resolve()
    if s.resolve() not in fn.parents or not fn.is_file() or h(fn.read_bytes())!=k:src_problem.append(v)
    if relative_for_comparison(v) not in listed:excluded.append(v)
  else:
   upstream=None;total=0;src_problem=[]
  yield [line['id'],d,base,c,manifest,str(len(listed)),str(len(problems)),h(upstream) if upstream is not None else "-",
         str(total),','.join(src_problem) or "-",','.join(changed) or "-",','.join(excluded) or "-"]
if __name__=='__main__':
 q,g,s=[Path(x) for x in sys.argv[1:4]]
 with q.open() as f:rows=list(csv.DictReader(f,delimiter='\t'))
 assert len(rows)==43
 print('ID\texperiment\tbaseline\tcommit\tmanifest_sha256\tlisted\tgit_bytes_mismatched\tupstream_manifest_sha256\tupstream_checked\tupstream_problem\tworking_tree_difference\tupstream_excluded')
 for x in setup(rows,g,s): print('\t'.join(x))
