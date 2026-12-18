'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
if(process.argv.length!==3)throw Error('usage: node replay.cjs AUDITED_C404_C406_C407_EXPECTED');
const raw=fs.readFileSync(process.argv[2]);
if(crypto.createHash('sha256').update(raw).digest('hex')!=='0313da394f5e710119ec7fa424cc8862ed1e457cece94e31c69d9ae7e95b054e')throw Error('different prior aggregate bytes');
const {c404,c406,c407}=JSON.parse(raw.toString('utf8'));
const W=[61,80,96,115], seen=W.map(k=>c407[k].chaptersWithVariant), T=c406.variantChapters;
if(T!==12||seen.join()!=='7,8,8,10')throw Error('different variant chapter marginals');
const repeatGaps=W.map(k=>k-c407[k].exactOnly-c407[k].both);
if(c406.exactPairs!==1||W.some(k=>c407[k].exactOnly+c407[k].both<=0)||
   new Set(repeatGaps).size!==1)throw Error('C453 spacing premise unavailable');
const knownExactGap=repeatGaps[0];
const types=[0];
for(let l=0;l<4;l++)for(let r=l;r<4;r++)types.push(((1<<(r-l+1))-1)<<l);
const low=[Infinity,Infinity,Infinity],high=[-Infinity,-Infinity,-Infinity];
let feasible=0;
function visit(j,left,marginals,below){
 if(j===types.length){
  if(left!==0||marginals.some((x,i)=>x!==seen[i]))return;
  feasible++;
  for(let i=0;i<3;i++){low[i]=Math.min(low[i],below[i]);high[i]=Math.max(high[i],below[i]);}
  return;
 }
 const mask=types[j];let cap=left;
 for(let i=0;i<4;i++)if(mask&(1<<i))cap=Math.min(cap,seen[i]-marginals[i]);
 for(let n=0;n<=cap;n++){
  const a=marginals.map((x,i)=>x+(mask&(1<<i)?n:0));
  const b=below.map((x,i)=>x+((mask&8)&&!(mask&(1<<i))?n:0));
  visit(j+1,left-n,a,b);
 }
}
visit(0,T,[0,0,0,0],[0,0,0]);
if(!feasible||W.slice(0,3).some((k,i)=>low[i]!==Math.max(0,seen[3]-seen[i])||high[i]!==Math.min(seen[3],T-seen[i])))
 throw Error('abstract interval feasibility mismatch');
const C=x=>x<2?0:x*(x-1)/2, b459={}, b460={};
for(const [arm,S] of Object.entries(c404.branches)){
 b459[arm]={};b460[arm]={};
 for(const [v,q] of Object.entries(S.edition)){
   const G=Object.values(q.strata),E=q.windows,U=q.unreadableWindows,total=q.slotOpportunities;
   if(total!==E+U||U<2||G.some(g=>g.exact!==0)||G.reduce((sum,g)=>sum+g.all,0)!==C(E))
     throw Error('C459 requires distinct observed windows and complete stratified pair screen');
   const e=G.reduce((sum,g)=>sum+g.oneWordChange,0),baseline=e+(4+e)*U+C(U);
   function loss(mode){
    let best=Infinity;
    for(let d=0;d<=C(U);d++){
      const denom=U+2*d,extra=Math.floor((U*U+denom-1)/denom);
      const q=Math.floor(2*d/U),r=2*d-q*U,S=(q+1)*(q+2),R=(U-r)*(q+2)+r*(q+1);
      const degrees=Math.floor((R+S-1)/S);
      const c=mode===0?U-d:mode===1?Math.max(U-d,extra):Math.max(U-d,extra,degrees);
      best=Math.min(best,d+(c<2?0:Math.max(0,3*c-(E-1-e))));
    }return best;
   }
   b459[arm][v]={eligibleDistinct:E,unobserved:U,observedOneWordDifferencePairs:e,
     upperBasic:baseline,upperUsingVertexRemoval:baseline-loss(0),
     upperUsingAlsoRandomOrdering:baseline-loss(1),upperAlsoUsingIntegerDegreeBalance:baseline-loss(2),
     allCandidateSlotPairs:C(total)};
   let m=0;while(m<E&&C(m-2)<=q.strata.sameDisjoint.all)m++;
   if(m<1)throw Error('fragment ceiling not computable');
   b460[arm][v]={eligibleStartsPerFragmentUpperBound:m,unobservedInWholeArm:U,
      startGapWithinFragmentUpperBound:m+U-1,wouldExcludeKnownExactGap:m+U-1<knownExactGap,
      wouldExcludeSameFragmentGapAtLeast96:m+U-1<96};
 }
}
console.log(JSON.stringify({c458:{referenceWidths:W,positiveChapterMarginals:seen,variantChapterUniverse:T,
 abstractIntervalFrequencyProfiles:feasible,widePositiveNarrowNegative:W.slice(0,3).map((k,i)=>({k,chapterCountBound:[low[i],high[i]],minimumGapRange:[k,114],wordSpanRange:[k+4,118]}))},
 c459MissingVariantCeilings:b459,c460SameFragmentOpportunityCeilings:b460,originalDataRead:false,manuscriptProbabilityEstimated:false}));
