'use strict';
const weighted=[[159,725,2,2],[159,566,9,11],[159,407,20,26]], T=[2,2,9,11,20,26], w=[1];
for(let j=1;j<6;j++)w.push(w.at(-1)*(T[j-1]+1));
const encode=v=>v.reduce((n,x,j)=>n+x*w[j],0), target=encode(T);
const pc=n=>n.toString(2).replace(/0/g,'').length;
function masks(l,weight,cap){
 const patterns=new Map();
 for(let U=0;U<1<<l;U++)if(pc(U)*weight<=T[1]){
  const b0=(U|U>>1)&((1<<(l-1))-1);
  for(let B=0;B<1<<(l-1);B++)if((B&b0)===b0&&pc(B)*weight<=T[3]){
   const t0=(B|B>>1)&((1<<(l-2))-1);
   for(let I=1;I<1<<(l-2);I++)if((I&t0)===t0&&pc(I)*weight<=T[5]){
    const a=[+!!U,pc(U),+!!B,pc(B),1,pc(I)].map(x=>x*weight);patterns.set(encode(a),a);
   }
  }
 }
 const all=new Map([[0,[0,0,0,0,0,0]]]);let accum=all;
 for(let h=1;h<=cap;h++){
  const next=new Map();
  for(const a of accum.values())for(const p of patterns.values()){
   const v=a.map((x,j)=>x+p[j]);if(v.some((x,j)=>x>T[j]))continue;
   const k=encode(v);all.set(k,v);next.set(k,v);
  }
  accum=next;
 }
 return {all,patterns:patterns.size};
}
if(weighted.map(z=>z[0]).some(n=>n!==159)||weighted[0][1]!==725||weighted.flatMap(z=>z.slice(2)).join()!==T.join())throw Error('archive values');
const G3=masks(3,1,20),G4=masks(4,2,10),G6=masks(6,1,20);
const perWeights=[];
for(let q6=46;q6<=82;q6+=2){
 const q=[2*q6-89,124-1.5*q6,q6],N=q.reduce((a,b)=>a+b,0);
 if(q[0]+2*q[1]+q[2]!==159||3*q[0]+8*q[1]+6*q[2]!==725)throw Error('q identity');
 perWeights.push({q,N,projection:new Map()});
}
for(const b of G4.all.values()){
 const deweighted=T.map((x,j)=>x-b[j]/2),key=deweighted.join(',');
 const eligible=perWeights.filter(({q})=>q[1]>=b[4]/2);
 for(const a of G3.all.values()){
  const v=a.map((x,j)=>x+b[j]);if(v.some((x,j)=>x>T[j]))continue;
  if(!G6.all.has(target-encode(v)))continue;
  for(const r of eligible)if(r.q[0]>=a[4])r.projection.set(key,deweighted);
 }
}
const rows=perWeights.flatMap(({N,projection:p})=>[...p.values()].map(v=>({N,v})));
function end(f){
 let min=rows[0],max=rows[0];
 for(const x of rows){if(f(x)<f(min))min=x;if(f(x)>f(max))max=x;}
 return [min,max];
}
const indices=[0,1,2,3,4,5];
const count=indices.map(j=>end(x=>x.v[j]).map(x=>x.v[j]));
const rate=[0,2,4].map(j=>end(x=>x.v[j]/x.N).map(x=>[x.v[j],x.N]));
const difference=(a,b)=>[end(x=>x.v[a]-x.v[b]).map(x=>x.v[a]-x.v[b]),end(x=>(x.v[a]-x.v[b])/x.N).map(x=>[x.v[a]-x.v[b],x.N])];
const TnotB=difference(4,2),BnotU=difference(2,0),TnotU=difference(4,0);
const Tc=end(x=>(x.v[4]-x.v[2])/(x.N-x.v[2])).map(x=>[x.v[4]-x.v[2],x.N-x.v[2]]);
if(JSON.stringify(Tc)!=='[[6,145],[11,95]]'||rows.some(x=>x.v[4]===11&&(x.v[0]!==1||x.v[2]!==5)))throw Error('conditional checks');
if(rows.length!==5043||perWeights.some(x=>!x.projection.size)||JSON.stringify(count)!=='[[1,2],[1,2],[5,9],[6,11],[11,20],[14,26]]'||JSON.stringify(rate)!=='[[[1,158],[2,104]],[[5,155],[9,104]],[[11,149],[20,104]]]'||JSON.stringify(TnotB)!=='[[6,11],[[6,152],[11,104]]]')throw Error('joint mask checks');
const out={
 C1244:{controlUnit:'numbered P row and normalized shared word type',componentLengths:[3,4,4,6],weightedOldRecords:159,weightedOldLetterPositions:725,distinctControlCountRange:[104,158],step:3,numberOfSizeChoices:perWeights.length},
 C1245:{weightedMissesWordsAndPositionsByOrder:weighted.map(z=>z.slice(2)),maskPatternCountsForLengthsThreeFourSix:[G3.patterns,G4.patterns,G6.patterns],withinWordAdjacentContainmentEnforced:true},
 C1246:{previousTrigramRateLowerBound:[10,149],newTrigramRateBounds:rate[2],reasonForIncrease:'odd affected bigram count cannot be contained in only doubled controls',ifExactlyElevenTrigramDeficientTheOtherAffectedCounts:[1,5]},
 C1247:{affectedWordAndMissingPositionBoundsByOrder:count,affectedWordRateBoundsByOrder:rate,distinctMultiwordMaskAggregatePossibilities:rows.length},
 C1248:{someTrigramMissingButNoBigramMissing:{counts:TnotB[0],rates:TnotB[1],priorC490BiCompleteDenominatorBoundsRetained:Tc},someBigramMissingButNoCharacterMissing:{counts:BnotU[0],rates:BnotU[1]}},
 C1249:{someTrigramMissingButNoCharacterMissing:{counts:TnotU[0],rates:TnotU[1]},jointMaskRelaxationOnly:true,allAdmissibleSizeChoicesRetained:true,actualDenominatorOrMaskObserved:false},
 C1250:{jointPWordTypes:102,atLeastTypesConfinedToOneAdmittedRowFromDisjointLengthGroups:rate[2][0][0]+10,knownFiveLetterTypesConfinedToOneRow:10,originalDataRead:false,oldReplayExecuted:false,verifiedPhysicalOrSemanticReadings:0}
};
process.stdout.write(JSON.stringify(out)+'\n');
