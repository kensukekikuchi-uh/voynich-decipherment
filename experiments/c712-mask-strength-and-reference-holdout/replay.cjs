'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
const pins=["0ca1d970b990c44076d469c2373d03bebdfa59aff56164347a19fb99f53fe866","26549fa7b6c58d73d6841f70a4852ad48009b7e5cd1c1bdbef85fbec05113f92","4590e6d85780ddb4aba346cdb7dca92efd183d45e1fdc525e69f8e3667791bb0","ba1048300ab7b056fabde4af8290db2b1356a203b4b8f7dd76a8791569f5d605"];
if(process.argv.length!==6)throw Error('pass four pinned aggregate results');
const previous=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(crypto.createHash('sha256').update(b).digest('hex')!==pins[i])throw Error('wrong archive input');return JSON.parse(b.toString('utf8'));});
function maskExperiment([a,b,c]){
const span=n=>Array.from({length:n},(_,i)=>i),sum=x=>x.reduce((p,q)=>p+q,0);
if(a.c402.active!==11||a.c402.nontrivialGroups.join()!=='2,3'||a.c402.conditionalKeys!=='12'||c.C578.distinctEligibleTypeSharedBetweenFolios!==1)throw Error('scope');
const paired=[[0,1],[2,3],[2,4],[3,4]], pnames=['B0','B1','B2'];
function build(k){const v=[0,0,0,0,0];if(k==='A')v[1]=1;
 if(k==='FULL'){v[3]=1;v[4]=2;}
 if(pnames.includes(k)){
  const eq=paired[1+pnames.indexOf(k)];const singled=[2,3,4].find(x=>!eq.includes(x));v[singled]=1;
 }
 return v;
}
const make=(q,k)=>span(k).map(i=>({id:q+'-'+i,kind:q}));
const first=[...make('A',1),...make('B0',6),...make('B1',1),...make('B2',1),...make('EMPTY',11)];
const r1=[first[1],{id:'other-B0-1',kind:'B0'},{id:'other-B0-2',kind:'B0'}];
const r2=[{id:'another-A',kind:'A'},{id:'only-full-B',kind:'FULL'},{id:'other-B0-3',kind:'B0'},{id:'other-B0-4',kind:'B0'},{id:'other-B1-1',kind:'B1'}];
const all=[...new Map([...first,...r1,...r2].map(t=>[t.id,t])).values()];
const support=X=>paired.map(([p,q])=>X.filter(w=>build(w.kind)[p]!==build(w.kind)[q]).length).sort((x,y)=>x-y);
if(first.length!==20||r1.length!==3||r2.length!==5||all.length!==27||support(first).join()!==a.c403.combined.support.join()||support(r1).join()!==b.panels.f68r1.pairSupport.join()||support(r2).join()!==b.panels.f68r2.pairSupport.join()||support(all).join()!==b.mergedPairSupport.join())throw Error('archive mismatch');
function* comp(sum,k,p=[]){
 if(k===1){yield [...p,sum];return}
 for(let i=0;i<=sum;i++)yield*comp(sum-i,k-1,[...p,i]);
}
const tag=[...comp(3,5)];
function bags(scale){return all.map((x,i)=>{const v=build(x.kind).map(t=>t*scale);return [...v,...tag[i],9-sum(v)];});}
const low=bags(1),high=bags(3);
for(const v of [low,high])if(new Set(v.map(a=>a.join())).size!==27||v.some(a=>sum(a)!==12||a.some(q=>q<0)))throw Error('tagging');
const keys=[[0,1],[1,0]].flatMap(A=>[[2,3,4],[2,4,3],[3,2,4],[3,4,2],[4,2,3],[4,3,2]].map(B=>[...A,...B,5,6,7,8,9,10]));
const dist=(u,v)=>sum(u.map((z,i)=>Math.max(0,z-v[i])));
const apply=(v,k)=>k.map(a=>v[a]);
const classes=[0,0,1,1,1,2,3,4,5,6,7];
const anchors=span(4).map(i=>classes.map(j=>i===0?1:((j>>(i-1))&1)));
if(anchors[0].length!==11||new Set(classes.map((_,i)=>anchors.map(t=>t[i]).join())).size!==8||anchors.some(x=>sum(x)>=12||keys.some(k=>dist(x,apply(x,k)))))throw Error('anchor fixtures');
let commonReports=0,different=0,same=0;
for(const [i,t] of all.entries()){
 const seen=[...low[i]];if(t.kind==='FULL'){seen[2]=1;seen[3]=1;seen[4]=1;}
 for(const k of keys){if(dist(seen,apply(low[i],k))>1)throw Error('no common center');commonReports++;}
 for(let i1=0;i1<keys.length;i1++)for(let j=i1+1;j<keys.length;j++){
  const d=dist(apply(low[i],keys[i1]),apply(low[i],keys[j])),D=dist(apply(high[i],keys[i1]),apply(high[i],keys[j]));
  if(d>0){if(D<3)throw Error('not robust');different++;}
  else{if(D!==0)throw Error('mask changed');same++;}
 }
}
function* choose(n,k,p=[],j=0){if(!k){yield p;return}for(let i=j;i<=n-k;i++)yield*choose(n,k-1,[...p,i],i+1);}
function cover(threshold){
 for(let k=1;k<=7;k++){
  let count=0;
  for(const I of choose(all.length,k))if(paired.every(([p,q])=>I.filter(i=>Math.abs(high[i][p]-high[i][q])>=3).length>=threshold))count++;
  if(count)return [k,count];
 }
 return null;
}
const correct=cover(1),oneErasure=cover(2);
if(correct.join()!==[b.threshold1.minimum,+b.threshold1.sets].join()||oneErasure.join()!==[b.threshold2.minimum,+b.threshold2.sets].join())throw Error('old minimum count mismatch');
return {
 C712:{syntheticMaskSupportBySource:[support(first),support(r1),support(r2),support(all)],candidateTypes:[first.length,r1.length,r2.length,all.length],actualDataRecreated:false,sharedSyntheticTypeCount:1,fixedSyntheticLengthPerType:12,fixedSyntheticCommonAnchorBags:4},
 C713:{weakArtificialWorldAllKeysCanProduceOneCommonReceivedVectorAcrossAllTypes:true,artificialKeyCount:keys.length,individualBallContainmentChecks:commonReports,perWordBudget:1,notOneErrorAcrossAllWords:true},
 C714:{strongArtificialWorldDifferentExactOutputsHaveDisjointNoisyBalls:true,distinctOutputKeyPairTypeChecks:different,sameOutputKeyPairTypeChecks:same,robustMinimumExtraTypesAndNumberOfSets:correct,oneKnownErasurePlusWithinWordNoiseMinimumAndNumberOfSets:oneErasure,actualRobustKeyOrDeciphermentVerified:false}
};
}
function referenceExperiment(data){
const ns=Array.from({length:5},(_,i)=>i),sum=a=>a.reduce((x,y)=>x+y,0),bit=i=>1<<i,pop=x=>{let n=0;while(x){n+=x&1;x>>=1;}return n;};
function* partitions(I,j=0,parts=[]){
 if(j===I.length){yield parts;return}
 for(let k=0;k<parts.length;k++)yield*partitions(I,j+1,parts.map((P,i)=>i===k?[...P,I[j]]:P));
 yield*partitions(I,j+1,[...parts,[I[j]]]);
}
function minflow(rows,edges){
 const n=rows.length+1,S=n,T=n+1,A=Array.from({length:n+2},()=>[]);
 const d=rows.map((value,i)=>value-(i?rows[i-1]:0)).concat([-rows[rows.length-1]]);
 function link(a,b,cap,c){A[a].push({u:b,rev:A[b].length,cap,c});A[b].push({u:a,rev:A[a].length-1,cap:0,c:-c});}
 for(const e of edges)link(e.left,e.right,1000,e.c);
 let needs=0;
 for(let i=0;i<n;i++){if(d[i]>0){link(S,i,d[i],0);needs+=d[i];}else if(d[i]<0)link(i,T,-d[i],0);}
 let cost=0;
 while(needs>0){
  const D=Array(n+2).fill(Infinity), P=Array(n+2).fill(null);D[S]=0;
  for(let it=0;it<n+1;it++)for(let j=0;j<n+2;j++)if(Number.isFinite(D[j]))for(const [k,e] of A[j].entries()){
   if(e.cap&&D[j]+e.c<D[e.u]){D[e.u]=D[j]+e.c;P[e.u]=[j,k];}
  }
  if(P[T]===null)return null;
  let f=needs;
  for(let j=T;j!==S;){const [a,k]=P[j];f=Math.min(f,A[a][k].cap);j=a;}
  for(let j=T;j!==S;){const [a,k]=P[j],e=A[a][k];e.cap-=f;A[j][e.rev].cap+=f;j=a;}
  needs-=f; cost+=f*D[T];
 }
 return cost;
}
function build(W,N,I,triple,rule,Lambda=0){
 const J=[...I].sort((a,b)=>W[a][0]-W[b][0]||W[a][1]-W[b][1]);
 let patterns=new Map();
 for(let x=Math.min(...J.map(i=>W[i][0]));x<=Math.max(...J.map(i=>W[i][1]));x++){
  const p=J.map((i,k)=>(W[i][0]<=x&&x<=W[i][1])?k:-1).filter(k=>k>=0);
  if(!p.length)continue;
  if(p.some((k,i)=>k!==p[0]+i))throw Error('noninterval');
  const mask=p.reduce((m,k)=>m|bit(J[k]),0),d=pop(triple&mask),duplicate=Math.max(0,d-1);
  if(rule==='hard'&&duplicate)continue;
  const c=rule==='weight'?duplicate+Lambda:rule==='priority'?duplicate*1000+1:1;
  patterns.set(mask,{left:p[0],right:p[p.length-1]+1,c});
 }
 return minflow(J.map(i=>N[i]),patterns.values());
}
const out=[];
for(const [ed,R] of Object.entries(data.report)){
 const W=R.C524.panelWordCountWindows,N=R.C524.referenceCountByTarget,cap=R.C524.eligibleReferenceFaceCap;
 const all=[...partitions(ns)];if(all.length!==52)throw Error('partition count');
 const t=[];let baseline=1000,known=0;
 for(const P of all){
  const z=P.map(I=>build(W,N,I,0,'hard'));if(z.includes(null))continue;
  baseline=Math.min(baseline,sum(z));if(sum(z)<=cap)known++;
 }
 if(baseline!==R.C526.minDistinctReferenceFacesInAnonymousModel||known!==R.C526.numberOfPartitionsNotExcludedByExactlyMatchedLengthsAndCap)throw Error('never vary legacy constraints');
 for(let mask=0;mask<32;mask++)if(pop(mask)===3){
  const I=ns.filter(x=>mask&bit(x)),want=sum(I.map(i=>N[i])),minim=[];
  let any=null,okay=0,acceptedPartitions=[];
  for(const P of all){
   const z=P.map(G=>build(W,N,G,mask,'hard'));
   if(!z.includes(null)){const c=sum(z);any=any===null?c:Math.min(any,c);if(c<=cap){okay++;acceptedPartitions.push(P.map(G=>G.map(x=>x+1)));}}
  }
  const canTriple=Math.max(...I.map(i=>W[i][0]))<=Math.min(...I.map(i=>W[i][1]));
  t.push({targets:I.map(i=>i+1),targetReferenceUses:want,minTotalFacesIfThisTripleDisjoint:any,partitionsMeetingCapWithThisTripleDisjoint:okay,acceptedPartitions,duplicateUsesLower:Math.max(0,want-cap),sharedDistinctFacesLower:Math.max(0,Math.ceil((want-cap)/(canTriple?2:1)))});
 }
 
const witnessDictionary={ZL:[[36,29],[61,45],[62,8],[79,2],[82,1],[94,35]],IT:[[42,25],[71,50],[89,9],[107,31]],RF:[[43,33],[72,43],[75,8],[86,7],[104,1],[106,28]]};
const chk=(X)=>{
 const counts=[0,0,0,0,0];let U=0,Utr=0,dup=0,reuse=0,AandTr=0;
 for(const v of X){const [l,n,G=ns]=v;
  const J=G.filter(i=>W[i][0]<=l&&l<=W[i][1]);
  if(!J.length)throw Error('unqualified reference');U+=n;
  J.forEach(i=>counts[i]+=n);
  const D=J.filter(i=>i>=2).length;if(D)Utr+=n;
  if(D>1){dup+=(D-1)*n;reuse+=n;}
  if(D&&J.includes(0))AandTr+=n;
 }
 if(counts.join()!==N.join()||U>cap)throw Error('infeasible anonymous witness');
 return {distinctTotal:U,distinctAmongTrio:Utr,trioDuplicateUses:dup,trioReusedDistinctFaces:reuse,firstComparisonIntersectionWithTrio:AandTr};
};
const example=chk(witnessDictionary[ed]);
const duplicatedUses=Math.min(...t.map(x=>x.duplicateUsesLower)), reusedFaces=Math.min(...t.map(x=>x.sharedDistinctFacesLower));
if(example.trioDuplicateUses!==duplicatedUses||example.trioReusedDistinctFaces!==reusedFaces)throw Error('not sharp');
let conditional=null;
if(ed==='IT'){
 const alternative=chk([[64,25,[0,1,2,4]],[80,29,[0,1,2,4]],[71,5,[0,1,2,4]],[107,11,[0,1,2,4]],[54,50,[3]]]);
 if(alternative.firstComparisonIntersectionWithTrio!==54||alternative.trioReusedDistinctFaces)throw Error('not sharp overlap');
 conditional={firstTwoComparisonReferenceSetsExactlySameUnderDisjointTrio:true,sameSetSize:59,intersectionOfEachWithDisjointTrioAtLeast:54,attainingAlternative:alternative};
}
out.push({edition:ed,cap,legacyFaces:baseline,triples:t,minimumDuplicateUsesOverAnyTriple:duplicatedUses,minimumReusedFacesOverAnyTriple:reusedFaces,attainmentForTargetsThreeFourFive:example,overlapFreeTrios:t.filter(x=>x.partitionsMeetingCapWithThisTripleDisjoint>0).map(x=>x.targets),conditional});
}
return {C715:out.map(({conditional,...x})=>x),C716:out.find(x=>x.edition==='IT').conditional};
}
function run(input){return {...maskExperiment(input.slice(0,3)),...referenceExperiment(input[3]),independentlyVerifiedManuscriptReadings:0};}
console.log(JSON.stringify(run(previous)));
