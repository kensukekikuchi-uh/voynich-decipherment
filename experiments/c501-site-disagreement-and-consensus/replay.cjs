'use strict';
const fs=require('node:fs'),crypto=require('node:crypto'),sha=x=>crypto.createHash('sha256').update(x).digest('hex');
if(process.argv.length!==6)throw Error('usage: node replay.cjs C296_EXPECTED C296_METHOD C287_EXPECTED C287_METHOD');
const a=fs.readFileSync(process.argv[2]), b=fs.readFileSync(process.argv[3]);
if(sha(a)!=='53945df92cebc17c08084724d9f3b5ff6c84f3d6ad0a9006bc060e67f8d0a426'||sha(b)!=='ad3eb2d86c4b91850effdb8849da9ded658e30832233ccb1109ab96f4a685e26')throw Error('wrong pinned C295–297 package');
const c=fs.readFileSync(process.argv[4]), d=fs.readFileSync(process.argv[5]);
if(sha(c)!=='31266ac4a4cf40fb66cd6b0d89038ae9ae4d543cba6926ddd6be6db55d2d7057'||sha(d)!=='82136283995492ed25a53dedc5ada92ef80e09cd123dc4c97c356cecd5920bac')throw Error('wrong pinned C285–288 package');
const {c296c297:{report}}=JSON.parse(a.toString('utf8'));
const {panels:admitted}=JSON.parse(c.toString('utf8'));
const sum=x=>x.reduce((a,b)=>a+b,0), pair=k=>k*(k-1)/2;
function partitions(n,m=n){
 return n===0?[[]]:Array.from({length:Math.min(n,m)},(_,j)=>j+1).flatMap(x=>partitions(n-x,x).map(v=>[x,...v]));
}
function stateTypes(kMax){
 const out=new Map();
 for(let k=2;k<=kMax;k++)for(let multi=0;multi<=k;multi++)for(const p of partitions(k-multi)){
   // All pairs containing a multiword record are unequal, so each such record is its own block.
   const pairs=pair(k),diff=pairs-sum(p.map(pair)),plurality=Math.max(...p, +!!multi);
   const counts=[pairs,diff,+!!multi,pairs-pair(k-multi)];
   const measures=[+(diff>0), +(2*plurality<=k), +(k>=3&&2*(plurality-1)>k-1),+(k===4)];
   out.set(JSON.stringify([counts,measures]),{counts,measures});
 }
 return [...out.values()];
}
function range(r,admission){
 const [sites,comparable,anyBoundaryOnly,anyMulti,compMulti]=r.sites,
  [pairs,same,boundaryOnly,difference]=r.pairs;
 if(anyBoundaryOnly||boundaryOnly||r.dottedPairs[0]||r.dottedPairs[1]||same+difference!==pairs||compMulti>anyMulti||sites-comparable<anyMulti-compMulti)
  throw Error('incompatible exact held aggregates');
 const W=Object.values(admission);
 if(W.some(r=>r[0]!==sites))throw Error('different numbered site universe');
 const kMax=W.length, usableByWitness=W.map(x=>x[1]), totalUsable=sum(usableByWitness);
 if(kMax<3||kMax>4)throw Error('unexpected witness count');
 const shapes=[];
 for(let k4=0;k4<=(kMax===4?comparable:0);k4++)for(let k3=0;k3+k4<=comparable;k3++){
   const k2=comparable-k3-k4;
   if(k2+3*k3+6*k4!==pairs)continue;
   const k1=totalUsable-(2*k2+3*k3+4*k4),k0=sites-comparable-k1;
   if(k1<0||k0<0||k1<anyMulti-compMulti)continue;
   const unfilled=usableByWitness.map(n=>n-(kMax===3?k3:k4));
   if(unfilled.some(x=>x<0))continue;
   // The largest size consumes all witnesses. The fixed profiles have at most one smaller-size
   // comparable site. One such site can take any required number of distinct positive residuals.
   const smallerSites=k2+(kMax===4?k3:0), smallerSize=k3&&kMax===4?3:2;
   if(smallerSites>1)throw Error('need full witness incidence matching for this profile');
   if(smallerSites&&unfilled.filter(Boolean).length<smallerSize)continue;
   shapes.push([k0,k1,k2,k3,k4]);
 }
 if(shapes.length!==1)throw Error('expected one compatible occupancy-by-size profile');
 const goal=[pairs,difference,compMulti,r.dottedPairs[2]],K=stateTypes(kMax);
 let DP=new Map([['0,0,0,0',[0,0,0,0,0,0,0,0]]]);
 for(let i=0;i<comparable;i++){
  const next=new Map();
  for(const [key,minmax] of DP){
   const prior=key.split(',').map(Number);
   for(const t of K){
    const counts=prior.map((x,j)=>x+t.counts[j]);
    if(counts.some((x,j)=>x>goal[j])||counts[0]+6*(comparable-i-1)<goal[0])continue;
    const tuple=counts.join(','),m=minmax.map((x,j)=>x+t.measures[Math.floor(j/2)]),old=next.get(tuple);
    next.set(tuple,old?m.map((x,j)=>j%2?Math.max(x,old[j]):Math.min(x,old[j])):m);
   }
  }
  DP=next;
 }
 const bounds=DP.get(goal.join(','));
 if(!bounds)throw Error('impossible published counts');
 return {sites,comparable,pairs,difference,compMulti,kMax,siteOccupancyByAdmittedWitnessCount:shapes[0],bounds:{anyLetterDisagreement:bounds.slice(0,2),
   noStrictMajority:bounds.slice(2,4),strictMajoritySurvivesAnyOneDeletion:bounds.slice(4,6),allFourAdmitted:bounds.slice(6,8)}};
}
const panels=Object.fromEntries(Object.entries(report).map(([n,r])=>[n,range(r,admitted[n])]));
const names=Object.keys(panels),vals=Object.values(panels);
const sumInterval=k=>[0,1].map(i=>sum(vals.map(p=>p.bounds[k][i])));
const counts={sites:sum(vals.map(v=>v.sites)),comparable:sum(vals.map(v=>v.comparable)),
 differingPairs:sum(vals.map(v=>v.difference)),pairs:sum(vals.map(v=>v.pairs))};
counts.withFewerThanTwoAdmitted=counts.sites-counts.comparable;
const C501={panels,affectedSiteBounds:sumInterval('anyLetterDisagreement'),counts};
const C502={increasingPairRateOrder:[...names].sort((x,y)=>panels[x].difference*panels[y].pairs-panels[y].difference*panels[x].pairs),
 guaranteeHigherSiteRate:[],canRankBothWays:[]};
for(const x of names)for(const y of names)if(x!==y){
 const a=panels[x],b=panels[y], A=a.bounds.anyLetterDisagreement,B=b.bounds.anyLetterDisagreement;
 if(A[0]*b.comparable>B[1]*a.comparable)C502.guaranteeHigherSiteRate.push([x,y]);
 if(x<y&&A[0]*b.comparable<B[1]*a.comparable&&A[1]*b.comparable>B[0]*a.comparable)C502.canRankBothWays.push([x,y]);
}
const C503={noStrictMajoritySiteBounds:sumInterval('noStrictMajority')};
const C504={strictMajoritySurvivesAnyOneDeletionSiteBounds:sumInterval('strictMajoritySurvivesAnyOneDeletion'),
 survivesRequiresAtLeastTwoRemaining:true,
 independentlyCertifiedManuscriptLabels:0};

function dropProfiles(name){
 const {siteOccupancyByAdmittedWitnessCount:shape,kMax,comparable}=panels[name], versions=Object.keys(admitted[name]), total=shape[kMax];
 const left=Object.fromEntries(versions.map(w=>[w,admitted[name][w][1]-total]));
 if(shape[2]!==1&&shape[2]!==0)throw Error('unexpected number of two-version sites');
 if(shape[2]===0){
  return {admissibleOnlyPairMasks:[],singleCountsByPairChoice:[left],comparableAfterLoss:Object.fromEntries(versions.map(w=>[w,[comparable,comparable]]))};
 }
 const pairMasks=[],lefts=[];
 for(const [i,v] of versions.entries())for(const w of versions.slice(i+1)){
   if(!left[v]||!left[w])continue;
   pairMasks.push(v+w);lefts.push({...left,[v]:left[v]-1,[w]:left[w]-1});
 }
 const comparableAfterLoss={};
 for(const w of versions){
   const scenarios=pairMasks.map(p=>comparable- +p.includes(w));comparableAfterLoss[w]=[Math.min(...scenarios),Math.max(...scenarios)];
 }
 return {admissibleOnlyPairMasks:pairMasks,singleCountsByPairChoice:lefts,comparableAfterLoss};
}
const C505=Object.fromEntries(names.map(n=>[n,dropProfiles(n)]));
if(String(C505.f68r3.admissibleOnlyPairMasks)!=='HV'||C505.f68r3.singleCountsByPairChoice[0].H!==report.f68r3.sites[3]-report.f68r3.sites[4])
 throw Error('r3 unique admission gate');
C505.f68r3.multiwordSitesWithoutComparatorAreHOnly=C505.f68r3.singleCountsByPairChoice[0].H;
const pairsOrder=['HU','HV','UV'];
function namedPartitions(ws){
 const out=[];
 function walk(g){
  if(g.length<ws.length){
    for(let j=0;j<=Math.max(-1,...g)+1;j++)walk([...g,j]);return;
  }
  const single=g.map((x,i)=>g.filter(y=>y===x).length===1?i:-1).filter(x=>x>=0);
  for(let m=0;m<(1<<single.length);m++){
    const multi=i=>single.some((x,k)=>x===i&&(m&(1<<k))!==0),diff=[0,0,0];
    let dottedPairs=0;
    for(let i=0;i<ws.length;i++)for(let j=i+1;j<ws.length;j++){
       diff[pairsOrder.indexOf(ws[i]+ws[j])]=+(g[i]!==g[j]);dottedPairs+=+(multi(i)||multi(j));
    }
    out.push([sum(diff),+!!m,dottedPairs,...diff]);
  }
 }
 walk([]);return out;
}
function disagreementVectors(){
 const goal=[report.f68r3.pairs[3],report.f68r3.sites[4],report.f68r3.dottedPairs[2]],shape=panels.f68r3.siteOccupancyByAdmittedWitnessCount;
 let dp=new Set(['0,0,0,0,0,0']);
 const admittedMasks=Array(shape[2]).fill('HV').concat(Array(shape[3]).fill('HUV'));
 for(const mask of admittedMasks){
    const all=namedPartitions([...mask]),next=new Set();
    for(const key of dp){
       const prior=key.split(',').map(Number);
       for(const v of all){const q=v.map((x,i)=>x+prior[i]);if(goal.every((x,i)=>q[i]<=x))next.add(q.join(','))}
    }
    dp=next;
 }
 return [...dp].map(k=>k.split(',').map(Number)).filter(q=>goal.every((x,i)=>q[i]===x)).map(q=>q.slice(3))
   .sort((a,b)=>a[0]-b[0]||a[1]-b[1]||a[2]-b[2]);
}
const vs=disagreementVectors();
const C506={pairOrder:pairsOrder,comparablePairCounts:[6,7,6],numberOfAnonymousDisagreementVectors:vs.length,
 disagreementCountBounds:pairsOrder.map((_,i)=>[Math.min(...vs.map(v=>v[i])),Math.max(...vs.map(v=>v[i]))]),
 disagreementVectors:vs};
console.log(JSON.stringify({C501,C502,C503,C504,C505,C506,originalDataRead:false,allBoundsAtDifferentEndpointsMayHaveDifferentWitnessAllocations:true}));
