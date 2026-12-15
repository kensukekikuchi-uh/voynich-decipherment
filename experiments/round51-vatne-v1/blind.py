"""Optionally reproduce the normalized local-only puzzle for independent checking. Not included in the distribution."""
from parallel import *
if __name__=='__main__':
 def collect():
  return {'key':modes['ij'],'input':{ed:[p for n,p in sourcegroups(ed)]for ed in edits},'witness':{m:english(m)[0] for m in ('line','page')}}
 assert len(sys.argv)==2
 save(sys.argv[1],collect());print(digest(Path(sys.argv[1]).read_bytes()))
