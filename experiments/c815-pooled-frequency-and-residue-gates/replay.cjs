'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
function verifiedFile(f,h){
 const b=fs.readFileSync(f);
 if(crypto.createHash('sha256').update(b).digest('hex')!==h)throw Error('C219 archival pin mismatch');
 return String(b);
}
if(process.argv.length!==4)throw Error('C219 README and archive expected output only');
verifiedFile(process.argv[2],'f5db09839c0d52bd513ea41134c16fa626694ef33fd7d0957fa2ef0e28cee852');
const old=JSON.parse(verifiedFile(process.argv[3],'b6d207967ab8b5a835298df1f3cdd29a4abe9a29a6198cc6f8df25fae3b255e5'));
const sum=xs=>xs.reduce((a,b)=>a+b,0),mod=(x,q)=>((x%q)+q)%q,
 gcd=(a,b)=>b?gcd(b,mod(a,b)):a,lcm=(a,b)=>a*b/gcd(a,b),keys=n=>Array.from({length:n},(_,i)=>i);
const arrays=[];
for(let a=0;a<=30;a++)for(let b=0;b<=20;b++)for(let c=0;c<=15;c++)for(let d=1;d<=12;d++){
 if(2*a+3*b+4*c+5*d===61)arrays.push([a,b,c,d]);
}
if(old[0][5][0][0]!==348||arrays.length!==348)throw Error('restricted A family count');
function fixture(counts,K,w,concentrate){
 const cap=keys(K).map(i=>w-(i===K-1)),rows=cap.map(()=>new Map());
 const push=(i,id)=>rows[i].set(id,(rows[i].get(id)??0)+1);
 if(concentrate){
  let i=0,used=0;
  for(let j=238;j<counts.length;j++){
   if(used+counts[j]>cap[i]){i++;used=0;}
   for(let q=0;q<counts[j];q++)push(i,j);
   used+=counts[j];
  }
  if(i+1>(w===30?3:6))throw Error('packing too many bins');
  let id=0;
  for(const [i,row] of rows.entries())for(let k=sum([...row.values()]);k<cap[i];k++)push(i,id++);
  if(id!==238)throw Error('singleton filler count');
 }else{
  let i=0;
  for(const [j,d] of counts.entries())for(let q=0;q<d;q++)push((i++)%K,j);
 }
 const obtained=Array(counts.length).fill(0);
 let excess=0;
 const slots=[];
 for(const [i,row] of rows.entries()){
  if(sum([...row.values()])!==cap[i])throw Error('row degree');
  for(const[j,n]of row){obtained[j]+=n;excess+=n-1;for(let v=0;v<n;v++)slots.push(j);}
 }
 if(JSON.stringify(obtained)!==JSON.stringify(counts))throw Error('pooled degree');
 return {excess,slots,cap};
}
function interpolate(a0,b,hi){
 const a=a0.slots.slice(), rows=a0.cap.map(()=>new Map()), owner=a0.cap.flatMap((n,i)=>Array(n).fill(i));
 for(const [j,id] of a.entries()){
  const u=rows[owner[j]];u.set(id,(u.get(id)??0)+1);
 }
 let excess=0,singleton=a.indexOf(0);
 const visits=new Set([0]);
 function swap(i,j){
  const x=a[i],y=a[j],ri=owner[i],rj=owner[j],previous=excess;
  if(x!==0&&y!==0)throw Error('buffer is not a singleton');
  if(ri!==rj){
   for(const [row,id,v] of [[ri,x,-1],[rj,y,-1],[ri,y,1],[rj,x,1]]){
    const p=rows[row],c=p.get(id)??0,n=c+v;
    excess+=Math.max(0,n-1)-Math.max(0,c-1);
    if(n)p.set(id,n);else p.delete(id);
   }
  }
  [a[i],a[j]]=[a[j],a[i]];
  singleton=x===0?j:i;
  if(Math.abs(excess-previous)>1)throw Error('interpolation step');
  visits.add(excess);
 }
 for(let i=0;i<a.length;i++)if(a[i]!==b[i]){
  const j=a.findIndex((x,k)=>k>i&&x===b[i]);
  if(j<0)throw Error('target differs in pooled profile');
  if(i===singleton||j===singleton)swap(i,j);
  else{
   const temp=singleton;
   swap(i,temp);swap(i,j);swap(j,temp);
  }
 }
 if(excess!==hi||visits.size!==hi+1||Math.min(...visits)!==0||Math.max(...visits)!==hi)
  throw Error('all integer excess values');
}
const h={};
for(const profile of arrays){
 const counts=Array(238).fill(1);
 profile.forEach((n,j)=>{for(let i=0;i<n;i++)counts.push(j+2);});
 const hi=299-counts.length;h[hi]=(h[hi]??0)+1;
 for(const [K,w] of [[10,30],[20,15]]){
  const a=fixture(counts,K,w,false),b=fixture(counts,K,w,true);
  if(a.excess!==0||b.excess!==hi)throw Error('packing edges');
  interpolate(a,b.slots,hi);
 }
}
const C815={family:'C219 A only; hypothetical balanced row capacities',anonymousProfiles:arrays.length,observations:299,singletons:238,
 exactMaximumPooledFrequency:5,assumedBalancedRowLayouts:[[10,30],[20,15]],
 minimumWithinRowDuplicateExcessForEveryProfileInEitherLayout:0,
 actualSignOrPanelLevelMembershipAndCapacitiesNotObserved:true};
const alphabet=[2,3,5,6,10,15,30];
function verifyResidues(sample){
 const M=sample.reduce((v,x)=>lcm(v,x[1]),1),got={},comp={};
 for(const s of [-1,1]){
   const possible=keys(30).filter(a=>sample.every(([i,m,y])=>mod(a+s*i,m)===y));
   const res=sample.map(([i,m,y])=>mod(y-s*i,m));
   const ok=sample.every(([,m],i)=>sample.every(([,n],j)=>mod(res[i]-res[j],gcd(m,n))===0));
   if(possible.length!==(ok?30/M:0))throw Error('CRT multiplicity');
   got[s]=possible.length;comp[s]=ok;
 }
 if(comp[-1]||comp[1]){
  const reversible=sample.every(([i,m])=>sample.every(([j,n])=>mod(2*(i-j),gcd(m,n))===0));
  if(reversible!==(comp[-1]&&comp[1]))throw Error('orientation condition');
 }
 return [got[-1],got[1]];
}
function perfect(im,base=11,sgn=1){return im.map(([i,m])=>[i,m,mod(base+sgn*i,m)]);}
let testCount=0;
for(const m of alphabet)for(const n of alphabet)for(let i=0;i<30;i++)for(let j=0;j<30;j++){
 const ts=perfect([[i,m],[j,n]]);
 verifyResidues(ts);verifyResidues([ts[0],[j,n,mod(ts[1][2]+1,n)]]);testCount+=2;
}
const C816={assumingExternalNumericResiduesAndCyclicNeighborModel:true,
 candidateOriginsPerDirectionWhenSatisfiable:'30/lcm(moduli)',
 ifOneDirectionFitsTheReverseFitsIffAllSharedModulusGCDsDivideTwiceTheAnchorOffset:true,
 artificialWholeRingKnownParity:verifyResidues(perfect(keys(30).map(i=>[i,2]))),
 artificialOneKnownResidueModTwoThreeFive:verifyResidues(perfect([[0,2],[4,3],[17,5]])),
 artificialWithSecondDistinctPositionResidueModThree:verifyResidues(perfect([[0,2],[4,3],[17,5],[6,3]])),
 artificialTwoCompositeModuliSixAndFifteen:verifyResidues(perfect([[0,6],[1,15]])),
 artificialTwoAnchorConditionsChecked:testCount,residueValuesForActualManuscriptNotKnown:true};
function deficit(rs,cs){
 if(sum(rs)!==sum(cs))throw Error('margins must describe identical population');
 const sorted=rs.slice().sort((a,b)=>b-a);
 return Math.max(...keys(rs.length+1).map(t=>sum(sorted.slice(0,t))-sum(cs.map(d=>Math.min(t,d)))));
}
const matrices=keys(512).map(m=>{
 const rs=[0,0,0],cs=[0,0,0];
 for(let i=0;i<3;i++)for(let j=0;j<3;j++)if(m&(1<<(3*i+j))){rs[i]++;cs[j]++;}
 return [rs,cs,sum(rs)];
});
const triples=keys(64).map(i=>[i%4,(i>>2)%4,(i>>4)%4]);let cases=0;
for(const rs of triples)for(const cs of triples)if(sum(rs)===sum(cs)){
 const max=Math.max(...matrices.filter(([a,b])=>a.every((n,i)=>n<=rs[i])&&b.every((n,i)=>n<=cs[i])).map(x=>x[2]));
 if(sum(rs)-max!==deficit(rs,cs))throw Error('unit cut condition');
 cases++;
}
const C817={requiresCommonCohortCompleteAllowedSignTypePairsAndEqualTotals:true,
 exactMinimumWithinRowExtraTokensFromSameMargins:'max_t(top_t_sign_totals - sum_j min(t,type_total_j))',
 anonymousCapacityExample:{rowTotals:[3,3,1],typeTotals:[3,3,1],minimumWithinRowExtraTokens:deficit([3,3,1],[3,3,1])},
 syntheticThreeByThreeMarginPairsVerified:cases,
 independentlyObservedSignSpecificDegreeInputs:false};
const C818={sameFixedAProfileCanHaveEveryIntegerFromZeroToItsMaximumInEachBalancedLayout:true,
 singletonBufferSwapInterpolationCases:696,
 maximumWithinRowDuplicateExcessHistogramAcross348Profiles:h,
 supportOfMaximumPerProfile:[Math.min(...Object.keys(h)),Math.max(...Object.keys(h))],
 provableUpperBoundOnRowsNeededToConcentrateNonSingletonTypesBySequentialPacking:{fullWidthThirty:3,fullWidthFifteen:6},
 concentratesCopiesButDoesNotRecoverAnyRealSignAssignments:true};
const panels=[[4,1],[11,-1],[22,-1]],ds=[1,...alphabet];
for(const s of [-1,1])for(let b=0;b<30;b++)for(const m of ds)for(const [a,d] of panels)for(let i=0;i<30;i++){
 const p=mod(a+d*i,m), q=mod(s*(a+d*i)+b,m);
 if(p!==mod(s*(q-b),m))throw Error('common uncalibrated renaming');
}
const rule=[-1,1].flatMap(s=>keys(30).map(a=>[a,s]));
const colors=(m,[a,s])=>keys(30).map(i=>mod(a+s*i,m));
function countUncalibrated(m,x,y){
 let n=0;
 for(const f of rule){
   const mapping=new Map();
   const bins=colors(m,f);
   bins.forEach((b,i)=>mapping.set(b,x[i]));
   if(bins.some((b,i)=>mapping.get(b)!==x[i])||new Set(mapping.values()).size!==m)continue;
   for(const d of rule)if(colors(m,d).every((b,i)=>mapping.get(b)===y[i]))n++;
 }
 return n;
}
const byModulus={};
for(const m of ds){
 const x=colors(m,panels[0]),y=colors(m,panels[1]);
 byModulus[m]=countUncalibrated(m,x,y);
 if(byModulus[m]!==60*(m<=2?60/m:30/m))throw Error('group kernel count');
}
const contrastY=colors(5,panels[1]).map(x=>x===0?1:x===1?0:x);
if(countUncalibrated(5,colors(5,panels[0]),contrastY)!==0)throw Error('incompatible shared palette control');
const C819={assumesUnknownUncalibratedCategoryPermutationForCyclicResidues:true,
 allSixtyAbsoluteOriginDirectionChoicesIndistinguishableInOnePanelWhenCompatible:true,
 sixtySharedCoordinateTransformationsSurviveSeveralPanelsWithSharedUnknownCalibrationIfAnyJointFitExists:true,
 syntheticTwoPanelSolutionCountsByModulus:byModulus,
 syntheticIndividuallyCompatiblePanelsThatHaveNoJointCalibrationExist:true,
 colorsAndOtherCategoriesNotShownToHaveNumericRole:true,
 originalSourcesRead:false,independentlyVerifiedManuscriptReadings:0};
for(const d of [{C815},{C816},{C817},{C818},{C819}])console.log(JSON.stringify(d));
