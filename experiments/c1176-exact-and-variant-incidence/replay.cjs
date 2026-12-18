'use strict';
const old={nWindows:13670,pairs:1525966,chapters:77,E:1,V:36,distinctV:36,contexts:34,width:[61,115],Epositive:[22,76],bothAt61:22};
const d=old.width[0]-old.Epositive[0];
if(old.E!==1||old.V!==old.distinctV||old.width[1]-old.Epositive[1]!==d)throw Error('geometry premise');
const margin=old.width[1]-1-d;
if(margin<3||d<7)throw Error('edge premise');
const partitions=[];
function rgs(a){
 if(a.length===4){partitions.push(a);return}
 const next=a.length?Math.max(...a)+1:0;
 for(let j=0;j<=next;j++)rgs([...a,j]);
}
rgs([]);
const delta=(a,b)=>a.map((u,j)=>u===b[j]?-1:j).filter(j=>j>=0);
const key=w=>w.join(',');
const dup=old.V-old.contexts;
if(dup>=4)throw Error('constant exclusion premise');
const counts=[],full=[];
function local(A) {
 const m=Math.max(...A)+1;
 const seq=[0,0,0,...A,0,0,0], ext=[0,1,2,7,8,9];
 let max=0;const top=[];
 function gen(q){
  if(q<ext.length){
   for(let val=0;val<=m;val++){seq[ext[q]]=val===m?10+q:val;gen(q+1)}
   return;
  }
  const W=Array.from({length:7},(_,j)=>seq.slice(j,j+4));
  const hit=new Set();
  for(let j=0;j<7;j++)if(j!==3){
   const n=delta(A,W[j]).length;
   if(n===0)return;
   if(n===1){const k=key(W[j]);if(hit.has(k))return;hit.add(k);}
  }
  max=Math.max(max,hit.size);
  if(hit.size===2)top.push(W);
 }
 gen(0);return {max,top};
}
function pairOK(L,R){
 const W=[...L,...R.map(w=>w.map(x=>x>=10?x+20:x))];
 const types=new Set(),contexts=new Set();
 for(let i=0;i<W.length;i++)for(let j=i+1;j<W.length;j++){
  if((i<7)===(j<7)&&j-i<4)continue;
  const diff=delta(W[i],W[j]);
  if(diff.length===0){if(i!==3||j!==10)return false;continue;}
  if(diff.length!==1)continue;
  const p=diff[0], type=[key(W[i]),key(W[j])].sort().join('|');
  if(types.has(type))return false;types.add(type);
  contexts.add(p+':'+key(W[i].filter((_,k)=>k!==p)));
  if(types.size-contexts.size>dup)return false;
 }
 return true;
}
for(const A of partitions)if(A.some(v=>v!==0)){
 const l=local(A);counts.push(l.max);
 if(l.top.some(L=>l.top.some(R=>pairOK(L,R))))full.push(A.join(''));
}
if(counts.length!==14||counts.some(n=>n!==2)||full.join()!=='0011,0101')throw Error('artificial enumeration');
function artificial() {
 const words=Array.from({length:240},(_,i)=>100+i);
 words.splice(91,6,...[0,0,0,1,1,1]);
 words.splice(128,10,...[0,0,1,0,0,1,1,0,1,1]);
 const W=words.slice(3).map((_,i)=>words.slice(i,i+4));
 const E=[],V=[],types=new Set(),contexts=new Set();
 for(let i=0;i<W.length;i++)for(let j=i+4;j<W.length;j++){
  const d=delta(W[i],W[j]);
  if(!d.length)E.push([i,j]);
  if(d.length===1){
   V.push([i,j]);const p=d[0];
   types.add([key(W[i]),key(W[j])].sort().join('|'));
   contexts.add(p+':'+key(W[i].filter((_,k)=>k!==p)));
  }
 }
 const inGroup=(p,s,k)=>p[0]>=s&&p[1]<s+k;
 const exactContainingGroups=[61,80,96,115].map(k=>{
  let count=0,both=0;
  for(let s=0;s+k<=W.length;s++){
   if(!E.some(p=>inGroup(p,s,k)))continue;
   count++;both+=+V.some(p=>inGroup(p,s,k));
  }
  return [k,count,both];
 });
 const attached=V.filter(([i,j])=>E[0].some(a=>i===a||j===a)).length;
 if(E.length!==1||attached!==4||V.length!==10||types.size!==10||contexts.size!==8||exactContainingGroups.map(x=>x[1]).join()!=='22,41,57,76'||exactContainingGroups.some(x=>x[1]!==x[2]))throw Error('synthetic local witness');
 return {exact:E.length,variant:V.length,distinctVariantTypes:types.size,contexts:contexts.size,attached,exactContainingGroups};
}
const out={
 C1176:{archive:old,inferredExactStartSeparation:d,minimumMarginInEligibleStarts:margin,exactTypeOccurrencesInItsChapter:2},
 C1177:{attachedRequiresOverlapWithOtherExactStart:true,geometryUpperBound:12,contextExcess:dup,contextOnlyUpperBound:4+dup},
 C1178:{constantFourWordTypeWouldRequireAtLeastContextExcess:4,constantFourWordTypeExcluded:true},
 C1179:{abstractNonconstantTypes:counts.length,perCenterMaxima:[...new Set(counts)],incidentVariantsUpperBound:2*Math.max(...counts),notIncidentVariantsLowerBound:old.V-2*Math.max(...counts)},
 C1180:{onlyLocallyAdmissibleAnonymousEqualityPatternsIfFourActuallyAttached:full,actualAttachmentCountUnknown:true,artificialWitness:artificial(),wholeOriginalAggregateReproduced:false},
 C1181:{sameExactPositionVariantCountObserved:false,allWidth61ExactGroupsAlsoContainSomeVariant:true,manuscriptReadings:0,originalDataRead:false,oldReplayExecuted:false}
};
process.stdout.write(JSON.stringify(out)+'\n');
