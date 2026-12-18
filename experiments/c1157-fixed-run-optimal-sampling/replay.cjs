'use strict';
const pop=n=>{let x=0;for(;n;n&=n-1)x++;return x;};
function result(N,L){
 if(L===1)return {knownRun:N-1,includingStatic:N};
 if(L===2)return {knownRun:N-Math.floor((N+4)/3),includingStatic:N-Math.ceil(N/3)};
 const q=Math.floor(N/L),R=N%L;
 const lens=Array.from({length:L},(_,r)=>q+Number(r<R));
 const B=lens.reduce((a,k)=>a+Math.floor(k/2),0);
 const good=lens.some((x,i)=>i>0&&i<L-1&&x%2===0);
 const inevitableEmptyAtB=good?0:q%2?(q+1)/2:q/2;
 return {knownRun:B+Number(inevitableEmptyAtB>1),includingStatic:B+Number(!good),B,good,inevitableEmptyAtB};
}
let fixtures=0, masks=0;
for(let N=1;N<=16;N++)for(let L=1;L<=N;L++){
 const windows=Array.from({length:N-L+1},(_,i)=>((1<<L)-1)<<i);
 const g=result(N,L);let A=Infinity,B=Infinity,emptyAtMinimumCover=new Set();
 for(let S=0;S<1<<N;S++){
  let c=true;for(let i=0;i<N-L;i++)if(!(S&((1<<i)|(1<<(i+L))))){c=false;break}
  if(!c)continue;
  const m=pop(S),e=windows.filter(z=>(S&z)===0).length;
  if(e===0)A=Math.min(A,m);if(e<=1)B=Math.min(B,m);
  if(g.B!==undefined&&m===g.B)emptyAtMinimumCover.add(e);
 }
 if(A!==g.includingStatic||B!==g.knownRun)throw Error('sample cover optimum');
 if(g.good===false&&(emptyAtMinimumCover.size!==1||!emptyAtMinimumCover.has(g.inevitableEmptyAtB)))throw Error('unavoidable blank windows on minimum vertex cover');
 fixtures++;masks+=1<<N;
}
const output={
 C1157:{fixedLengthKnown:LLabel(),staticAndLocalizationCasesSeparate:true,nonadaptiveNoError:true,previousGraphCriterionPreserved:true},
 C1158:{forAtLeastThree:'B is sum floor(chainSize/2); if some interior residue chain has even size, B suffices',includingStaticWhenNoInteriorEven:'B+1',construction:'one interior residue selected in even-numbered blocks and all others in odd-numbered blocks'},
 C1159:{whenNoInteriorEvenAndQOdd:'every minimum vertex cover leaves (q+1)/2 empty windows (R=0 or R=1)',whenNoInteriorEvenAndQEven:'every minimum vertex cover leaves q/2 empty windows (R=L-1)',knownPresenceAddOneOnlyIfUnavoidableEmptyCountExceedsOne:true},
 C1160:{lengthOneStatic:'N',lengthOneKnown:'N-1',lengthTwoStatic:'N-ceil(N/3)',lengthTwoKnown:'N-floor((N+4)/3)'},
 C1161:{syntheticDimensionsChecked:fixtures,syntheticMasksConsidered:masks,actualRegisteredStatesAvailable:false},
 C1162:{doesNotSupplyErrorCorrectionOrNaturalSemantics:true,sourceDataRead:false,independentlyVerifiedManuscriptReadings:0}
};
function LLabel(){return 'known L in [1,N], a single occupied run with possible separate static alternative'}
process.stdout.write(JSON.stringify(output)+'\n');
