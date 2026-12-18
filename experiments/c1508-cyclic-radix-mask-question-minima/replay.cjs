'use strict';
// New artificial fixture and exact tests; no source files.
function multiFixed(groups, mult, limit) {
 const toBit=x=>1n<<BigInt(x); const FULL=(1n<<63n)-1n;
 const xs=groups.map(g=>g.map(row=>row.flatMap((v,j)=>v.map(k=>k+[0,29,53][j])).reduce((s,x)=>s|toBit(x),0n)));
 const unique=new Set(xs[0].flatMap(x=>xs[1].map(y=>(x^y).toString())));
 const D=Array.from(unique,BigInt);const pop=x=>{let k=0;while(x){x&=x-1n;k++;}return k;};
 let visits=0;
 const dfs=(rows,can,k)=>{
  ++visits;if(!rows.length)return[];if(k<1)return null;
  let branch=0n,min=Infinity,bestNeed=0;
  for(const [x,r] of rows){if(r>k)return null;const elig=x&can, n=pop(elig);if(n<r)return null;
   if(n-r<min||(n-r===min&&r>bestNeed)){min=n-r;branch=elig;bestNeed=r;}}
  while(branch){
   const bit=branch&-branch;branch^=bit;
   const left=[];for(const [x,r] of rows) {const t=r-Number(Boolean(x&bit));if(t)left.push([x,t]);}
   const z=dfs(left,can^bit,k-1);if(z)return [bit,...z];
   can^=bit;
  }return null;
 };
 const z=dfs(D.map(d=>[d,mult]),FULL,limit);
 return {mult,limit,possible:Boolean(z),visits,solution:z?.map(n=>n.toString(2).length-1)};
}
function support(order){
  const L=[29,24,10],p=Array.from({length:21},()=>[[],[],[]]);let cursor=0;
  for(const j of order)for(let i=0;i<L[j];i++)p[cursor++%21][j].push(i);
  const out=[];
  for(let a=0;a<21;a++) for(let b=a+1;b<21;b++) {
    const mask=p[a].map((v,j)=>v.concat(p[b][j]).sort((x,y)=>x-y));
    if(mask.map(v=>v.length).join() === '2,3,1') out.push(mask);
  }
  return out;
}
function adaptive(groups, limit) {
  const N=[29,24,10], Q=[];
  for(let j=0;j<3;j++) for(let k=0;k<N[j];k++) {
    const codes=groups.map(g=>g.reduce((v,m,i)=>v|(m[j].includes(k)?1<<i:0),0));
    if(codes.some(Boolean))Q.push(codes);
  }
  const seen=new Map();
  function fit(a,b,d) {
    if(!a||!b)return true;
    if(!d)return false;
    const id=[a,b,d].join();if(seen.has(id))return seen.get(id);
    for(const [u,v] of Q) {
      const yes=[a&u,b&v], no=[a&~u,b&~v];
      if(!yes.some(Boolean)||!no.some(Boolean))continue;
      if(fit(...yes,d-1)&&fit(...no,d-1)){seen.set(id,true);return true;}
    }
    seen.set(id,false);return false;
  }
  return fit(2**groups[0].length-1,2**groups[1].length-1,limit);
}
function report() {
 const groups=[support([0,1,2]),support([0,2,1])], positions=[0,29,53];
 const bits=groups.map(g=>g.map(m=>m.flatMap((v,j)=>v.map(x=>x+positions[j])).reduce((z,k)=>z|(1n<<BigInt(k)),0n)));
 const D=bits[0].flatMap(x=>bits[1].map(y=>x^y));const counts={};
 function pop(x){let n=0;while(x){x&=x-1n;++n;}return n;}
 for(const d of D){const n=pop(d);counts[n]=(counts[n]||0)+1;}
 const min=Math.min(...Object.keys(counts).map(Number));
 const must=D.filter(d=>pop(d)===min).reduce((x,y)=>x|y,0n);
 const endpoints=[[1,5,6],[2,11,12],[3,21,22],[4,31,32]].map(([multiplicity,lower,upper])=>{
   const a=multiFixed(groups,multiplicity,lower),b=multiFixed(groups,multiplicity,upper);
   const witness=b.solution?.reduce((p,k)=>p|(1n<<BigInt(k)),0n);
   return [multiplicity,lower,a.possible,upper,b.possible,witness===undefined?null:Math.min(...D.map(d=>pop(d&witness)))];
 });
 return {groupSizes:groups.map(x=>x.length),crossPairs:D.length,crossDistanceCounts:counts,minCrossDistance:min,
   fixedEndpoints:endpoints,minimumDistancePairUnion:pop(must),unionSupportsDistance:Math.min(...D.map(d=>pop(d&must))),
   adaptiveDepth0through4:Array.from({length:5},(_,k)=>adaptive(groups,k)),physicalObservations:0};
}
console.log(JSON.stringify(report()));
