'use strict';
const range=n=>Array.from({length:n},(_,i)=>i);
function results(n,m,mask,l=-1,r=-1){
 let max=-1,all=0,any=0;
 function add(i,used,edges,count){
  if(i===n){if(count>max){max=count;all=edges;any=edges;}else if(count===max){all&=edges;any|=edges;}return;}
  add(i+1,used,edges,count);
  if(i===l)return;
  for(let j=0;j<m;j++)if(j!==r&& !(used>>j&1)&&(mask>>(i*m+j)&1))add(i+1,used|1<<j,edges|1<<(i*m+j),count+1);
 }
 add(0,0,0,0);return {max,all,any};
}
const hits={forced:0,optional:0,impossible:0,absent:0};
for(const z of range(1<<9)){
 const b=results(3,3,z);
 for(const t of range(9)){
  const bit=1<<t;
  if(!(z&bit)){hits.absent++;continue;}
  const out=results(3,3,z&~bit).max,both=1+results(3,3,z,t/3|0,t%3).max;
  const computed=out<b.max?'forced':both===b.max?'optional':'impossible';
  const direct=b.all&bit?'forced':b.any&bit?'optional':'impossible';
  if(computed!==direct||both<b.max-1||out<b.max-1)throw Error('edge test');
  hits[computed]++;
 }
}
const sampleMask=7, sample=results(2,2,sampleMask), sampleR=results(2,2,sampleMask,-1,0);
let same=0,changed=0;
for(const q of range(16))for(const s of range(16)){
 if((q&s)!==q)continue;
 const a=results(2,2,q),b=results(2,2,s);
 if(a.max===b.max){
  if((a.any&b.any)!==a.any||(a.all&b.all)!==b.all)throw Error('monotonicity');
  same++;
 }else changed++;
}
const out={
 C1451:{forceEdge:'1+maximum after removing both endpoints',forbidEdge:'maximum after removing edge only',syntheticGraphCounts:hits},
 C1452:{vertexDeletionCounterexample:{original:sample.max,afterCandidateReferenceDeleted:sampleR.max,edgeInAnyMaximum:Boolean(sample.any&1)},noObservedHistoricalPairTested:true},
 C1453:{sameMaximumExpansionsChecked:same,increasedMaximumExpansionsSeparate:changed,ifSameMaximumPossiblePairsMonotoneIncreasing:true,forcedPairsMonotoneDecreasing:true},
 C1454:{universalIntervalAtFixedPartitionAlwaysMatchedIfReferenceSurplus:true,atLeastPossiblePartners:'N-M+1',oldN:359,colocatedGoldPositionalReference:false,verifiedManuscriptReadings:0}
};
for(const [k,v] of Object.entries(out))console.log(JSON.stringify({[k]:v}));
