"""Independent Venetian register check. Its complete text is not redistributed.
Set VM_STENO to the folder containing the original unexpanded independent.txt as read,
or pass a new register transcription argument for a non-identical independent rerun."""
from factors import *
def getr():
 if len(sys.argv)==2 and sys.argv[1]!='--check':
  path=Path(sys.argv[1]);lines=path.read_text().splitlines();r=[]
  for line in lines:
   if line.startswith(f'{len(r)+1:02d} '):r.append(line[3:])
   if len(r)==8:break
  assert len(r)==8
  return {u:[st.latin(v,u=='expanded')for v in r]for u in ['visible','expanded']}
 return st.plain()
def main():
 runs={}
 for tag,lines in getr().items():
  reg=''.join(lines);result=runs[tag]=dict(textHash=sig(reg),length=len(reg),readings={})
  for key,(src,h)in control_sources({}).items():
   if key=='Pasini':continue
   pt=''.join(h[x]for x in src);n=len(pt);m=len(reg)
   profile=[alignment(src,h,reg[i:i+n])['inconsistent']for i in range(m-n+1)]
   dist,end,beg=st.dyn(pt,reg)
   # Exact multiplicity alone, global register and every same-length window, unknown sign lengths.
   # The scan must permit all start positions as before. Nonrejection for one offset suffices.
   ref=Ref(reg);s=Source(src);whole=s.solve(ref.stats());possible=[]
   for i in range(m-n+1):
    u=s.solve(ref.stats(i,i+n))
    if u['bound']>=n:possible.append(i)
   result['readings'][key]=dict(L=n,unknown=s.u,starts=m-n+1,minConflicts=min(profile),
      offsetWithFewest=profile.index(min(profile)),exactConsistentStarts=profile.count(0),
      globalBound=whole['bound'],remainingFrequencyStarts=len(possible),
      firstRemainingFrequencyOffset=possible[0]if possible else None,
      previousKnownKeyEditDistance=dist,previousSpan=[beg,end])
 print(json.dumps(runs,indent=1))
 if len(sys.argv)==1 or sys.argv[1]=='--check':saved('register.json',runs)
if __name__=='__main__':main()
