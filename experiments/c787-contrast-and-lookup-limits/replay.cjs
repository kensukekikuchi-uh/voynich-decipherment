'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
const [herbFile,starBasisFile,starSeatFile,classFile]=process.argv.slice(2);
if(process.argv.length!==6)throw Error('expected four earlier anonymous JSONL archives');
function read(path,sha){
 const b=fs.readFileSync(path);
 if(crypto.createHash('sha256').update(b).digest('hex')!==sha)throw Error('aggregate SHA-256 mismatch');
 return String(b).trim().split('\n').map(JSON.parse);
}
const herb=read(herbFile,'4f01f3aad3ff6580511668b9bd855e234fbbd7b835587b00533cfd61cdacb0b0');
const [starBasis]=read(starBasisFile,'31266ac4a4cf40fb66cd6b0d89038ae9ae4d543cba6926ddd6be6db55d2d7057');
const [starSeat]=read(starSeatFile,'3fb00f31f62d4bca857ed33aaa1e5b1d299770ad6e896562a4a7dc3b4d15a492');
const classes=read(classFile,'dcab9680cd2753466672e4a09c404c98d0c5b8ff6698dc8e9e705447b57ed9c9');
const minmax=xs=>[Math.min(...xs),Math.max(...xs)],same=(a,b)=>JSON.stringify(a)===JSON.stringify(b);
const C787=Object.fromEntries(herb.map(([edition,rs,direct])=>{
 if(rs.length!==9||rs.some(r=>r[3]<1||r[5]!==0||r[6]!==0)||direct.length!==2||
    direct.some(d=>d[0]!==true||d[2]!==0)||direct[0][1]!==direct[1][1])throw Error('herbal archive conditions');
 const unm=[...rs.map(r=>r[7][0]-r[7][1])];
 return [edition,{fixedTargetProposals:rs.length,observedTargetHits:0,
   minimumOtherCandidateFacesGuaranteedTiedAtZero:Math.min(...unm),
   countsOfOtherCandidateFacesTiedAtZero:unm,directLabelTests:[2,direct[0][1],0]}];
}));
// The two old pre-verified aggregate projections below come from the pinned C131-X
// and C115-E archives. These are numerical inputs, not recomputation on old texts.
const widthArchive={
 AO:[6435,150,2,2686,298,112,704,361,106],
 AS:[1,1,0,1,1,1,1,-1,106],
 AT:[3,3,0,3,3,3,3,-1,106],
 BO:[1050,64,1,558,62,43,115,361,106],
 BS:[1,1,0,1,1,1,1,-1,106],
 BT:[2,2,0,2,2,2,2,-1,106]
}; // old minimum-width >=2 full equality is zero independently in every band and cap.
const C788=Object.fromEntries(Object.entries(widthArchive).map(([k,[p,g12,f12,gwide,fwide,g212,g2,s12,swide]])=>{
 if(f12>fwide||g212>g2||!fwide||swide!==106)throw Error('width archive conditions');
 return [k,{placements:p,gapPassMinOneCappedOrWide:[g12,gwide],
  wideEqualityFeasible:fwide,mandatoryOverTwelve:[fwide-f12,fwide],
  gapPassMinTwoCappedOrWide:[g212,g2],fullEqualityFeasibleMinTwo:0,
  minArchiveScoreCappedOrWide:[s12<0?null:s12,swide],bothExtremesForcedForAllWideSolutionsOfFeasiblePlacementsWithNoCappedSolution:true}];
}));
const vCounts=['f68r1','f68r2','f68r3'].map(x=>starBasis.panels[x].V[1]);
if(!same(starBasis.vBaseRate.allOther,[52,52])||starBasis.vBaseRate.distinctAmongAll!==53||
 vCounts.reduce((a,b)=>a+b,0)!==52||vCounts[2]!==7)throw Error('V archived uniqueness gate');
const stats=starSeat.C506,r3=starSeat.C501.panels.f68r3;
if(!same(starSeat.C505.f68r3.admissibleOnlyPairMasks,['HV'])||
 !same(stats.comparablePairCounts,[6,7,6])||
 !same(r3.siteOccupancyByAdmittedWitnessCount,[1,2,1,6,0])||r3.difference!==9||r3.compMulti!==2)
 throw Error('r3 admission gate');
function choices(names,kind){
 const partitions=kind===2?[[0,0],[0,1]]:[[0,0,0],[1,0,0],[0,1,0],[0,0,1],[0,1,2]];
 return partitions.flatMap(p=>{
   const ans=[];
   for(let m=0;m<(1<<p.length);m++){
     if(p.some((c,i)=>(m>>i&1)&&p.filter(d=>d===c).length!==1))continue;
     const diff=[0,0,0];let mPairs=0;
     for(let i=0;i<p.length;i++)for(let j=i+1;j<p.length;j++){
       diff[['HU','HV','UV'].indexOf(names[i]+names[j])]=+(p[i]!==p[j]);
       if((m>>i&1)||(m>>j&1))mPairs++;
     }
     const hv=+!diff[1], uv=+(kind===3&&!diff[2]);
     ans.push([diff[0]+diff[1]+diff[2],+!!m,mPairs,...diff,hv,uv,+!!(hv||uv),hv*uv]);
   }
   return ans;
 });
}
let states=new Set(['0,0,0,0,0,0,0,0,0,0']);
for(const [i,s] of ['HV','HUV','HUV','HUV','HUV','HUV','HUV'].entries()){
 const next=new Set();
 for(const q of states)for(const v of choices(s,i===0?2:3)){
   const a=q.split(',').map((x,j)=>Number(x)+v[j]);if(a[0]<=9&&a[1]<=2&&a[2]<=4)next.add(a.join(','));
 }
 states=next;
}
const keep=[...states].map(s=>s.split(',').map(Number)).filter(a=>a[0]===9&&a[1]===2&&a[2]===4);
const vectors=[...new Set(keep.map(a=>a.slice(3,6).join(',')))].sort();
if(!same(vectors,stats.disagreementVectors.map(v=>v.join(',')).sort()))throw Error('r3 named disagreement replication');
const C789={VUniqueWholeLabelIndividualStarPositions:52,VIncludedByPanel:vCounts,
 r3:{HToVSameEditorialNumberWithUniqueVCandidate:[minmax(keep.map(a=>a[6])),7],
 UToVSameEditorialNumberWithUniqueVCandidate:[minmax(keep.map(a=>a[7])),6],
 eitherSourceAtSameEditorialNumber:[minmax(keep.map(a=>a[8])),7],
 bothSourcesAtSameEditorialNumber:[minmax(keep.map(a=>a[9])),6]},
 r3AggregateUnequalWitnessPairs:9,notIndependentPhysicalEdits:true,actualOffNumberMatchesNotKnown:true};
function profile(a){
 const b=a.slice().sort((p,q)=>q-p),N=276,S=b.reduce((x,y)=>x+y,0);
 const rs=[[],[],[]];
 for(let w=0;w<=b[2];w++)for(let v=w;v<=N;v++){
   const u=S-v-w;if(u<v||u>N||v+w>b[1]+b[2])continue;
   const d=v-w,rem=b.map(x=>x-w);
   if(rem.reduce((m,x)=>m+Math.min(x,d),0)<2*d)throw Error('double allocation');
   for(const [i,t] of [u,v,w].entries())rs[i].push(t);
 }
 const bounds=rs.map(minmax);
 return {maximumRetainedByArchiveEdition:a,retainedVoteCapacity:S,exactCapAnonymousJointProfiles:rs[0].length,
  arbitraryMatchOptimaUpperAtLeastOneTwoThree:[N,Math.min(N,Math.floor(S/2),b[1]+b[2]),b[2]],
  exactCapAnonymousBoundsAtLeastOneTwoThree:bounds,
  lowerBoundStartsRetainedInAtMostOneOfThreeMaxMatchSolutions: N-bounds[1][1],
  atMaximumThreeWayCountAnonymousTwoWayOrMoreUpper:Math.min(Math.floor((S-b[2])/2),b[1]+b[2]-b[2])};
}
const C790={commonEditorialStarts:276,editionOrder:['ZL','IT','RFProjection'],
 V:{archiveMatchMaxima:[330,329,330],...profile([126,113,129])},
 U:{archiveMatchMaxima:[330,330,330],...profile([168,128,139])},
 realLocuswiseOverlapAndModelSetInclusionUnknown:true};
const codes=['B','C','H','P','S','T'];
function classPairs(links,subset){
 const adj=Object.fromEntries(codes.map(x=>[x,[]]));
 for(const [pair,c] of links)if(subset.has(c)){
    adj[pair[0]].push(pair[1]);adj[pair[1]].push(pair[0]);
 }
 const out=[];
 for(const [i,a] of codes.entries()){
   const reach=new Set([a]),todo=[a];
   while(todo.length){for(const b of adj[todo.pop()])if(!reach.has(b)){todo.push(b);reach.add(b);}}
   for(const b of codes.slice(i+1))if(reach.has(b))out.push(a+b);
 }
 return out;
}
const C791=Object.fromEntries(classes.map(([edition,matches,[nCells,nTypes,nOcc,components,byPair]])=>{
 if(!same(components,['BCHPT','S'])||nTypes!==6||nOcc!==26||nCells!==21)throw Error('class support gate');
 const links=byPair.flatMap(([pair,quires])=>[...quires].map(q=>[pair,q]));
 const qs=[...new Set(links.map(x=>x[1]))].sort();
 if(qs.length!==5||links.length!==nOcc-nCells||!same(byPair,[['BT','M'],['CT','N'],['HP','O'],['HT','AH']]))
   throw Error('distinct mixed-cell support gate');
 // Splitting the five relevant quire codes; complementary subsets suffice since
 // disconnected subsets can be enlarged without breaking identification.
 const shared=new Set();
 const dual=[];
 for(let m=1;m<(1<<qs.length)-1;m++){
   const a=new Set(qs.filter((_,i)=>m>>i&1)),b=new Set(qs.filter(q=>!a.has(q)));
   const inter=classPairs(links,a).filter(p=>classPairs(links,b).includes(p));
   const splitAH=a.has('A')!==a.has('H');
   if(!same(inter,splitAH?['HT']:[]))throw Error('dual quire split');
   inter.forEach(p=>shared.add(p));
   if(a.size===1&&inter.length)dual.push([...[...a],inter[0]]);
 }
 const r=nOcc-(nCells+nTypes-components.length);
 if(!same(matches,edition==='ZL'?[194,4,3,4,1]:[194,0,0,0,0]))throw Error('strict matched-pair summary');
 return [edition,{mixedCells:links.length,typesPerMixedCell:2,
  replicatedAdditivePairContrasts:[...shared],singleQuireEvaluationWithOtherQuiresTraining:dual,
  classCellMeanLackOfFitDegrees:r,strictLengthMatchedHToTPairs:0}];
}));
for(const payload of [{C787},{C788},{C789},{C790},{C791,originalSourcesOpened:false,independentlyVerifiedReadings:0}])
 console.log(JSON.stringify(payload));
