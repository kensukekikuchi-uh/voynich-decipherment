'use strict';
const fs=require('node:fs'),crypto=require('node:crypto');
const pins=["a2e5b0cc8f9c56cec03b6592fc2f0ccb54b7007cfe5872767c34d25ae2d32f14","16d0feb1d07ee683a81f1d8ebe5bf9abc3be160be058d5c7f5ba0da30a0340d2"];
if(process.argv.length!==4)throw Error('pass pinned aggregate and frozen method bytes');
const previous=process.argv.slice(2).map((p,i)=>{const b=fs.readFileSync(p);if(crypto.createHash('sha256').update(b).digest('hex')!==pins[i])throw Error('wrong archive input');const t=b.toString('utf8');return i===0?JSON.parse(t):t;});
function run(A,method){
if(!method.includes("p=f.slice(k,k+n);if(p.every(Boolean))a.push(p)")||!method.includes("const q=ls[0]")||!method.includes("add(index.L,w.join('.'),j)"))throw Error('archived window logic not pinned');
const q=A.c341, caps=[2,3,4,10];
if(!Object.values(q[10]).every(x=>x.denominators.join()==='1,1,2,1'&&x.L.all.join()==='1,0,0,0,0'))throw Error('archive scope');
const sum=x=>x.reduce((a,b)=>a+b,0),span=n=>Array.from({length:n},(_,i)=>i),C723={eachHistoricalVersionHasTwoEligibleTenWordWindowsInOneSameNumberedRow:true,possibleLongestParsedEligibleRunInEitherVersion:[10,11],perVersionAlternativeRunStructuresAtLeastTen:[[11],[10,10]],acrossVersionsMaximumLengthOfAnEligibleLiteralCommonRunBound:[10,11],relativeOffsetSubwindowsSharedFromOneTenWordMatch:span(10).map(i=>[i+1,10-i]),firstTenWordWindowEqualityNotDetermined:true,ifFirstWindowsDifferBothWindowListsHaveSameTypesInReverseOrder:true,commonDistinctTenWordSequenceBounds:[1,2],numberOfExactMatchingPairsOfWindowOccurrencesPossible:[1,2,4],semanticReadingOrPhysicalWindowVerification:false};
function eligible(v,k){return q[k][v==='H'?'H>V':'V>H'].denominators[0];}
function wins(v,k){return q[k][v==='H'?'V>H':'H>V'].denominators[2];}
function* comps(weights,rest,maxCount,p=[]){
 if(p.length===weights.length){if(rest===0)yield p;return}
 const j=p.length,unit=weights[j];
 for(let c=0;c<=Math.min(maxCount,Math.floor(rest/unit));c++)yield*comps(weights,rest-c*unit,maxCount-c,[...p,c]);
}
const C724=[];
for(const v of ['H','V']){
 const W=caps.map(k=>wins(v,k)),Q=caps.map(k=>eligible(v,k));
 const N2=W[0]-W[1],N3=W[1]-W[2],R2=N2-N3, results=[];
 for(const [r10,r11] of [[2,0],[0,1]]){
  const F=[];
  for(const r of comps([1,2,3,4,5,6],W[2]-7*r10-8*r11,N3-r10-r11)){
   const r3=N3-sum(r)-r10-r11;
   if(r3<Q[1]-Q[2]||sum(r)<Q[2]-Q[3]||R2<Q[0]-Q[1])continue;
   const dist=[0,0,R2,r3,...r,r10,r11];
   const f=k=>sum(dist.map((c,j)=>c*Math.max(0,j-k+1)));
   if(caps.some((k,i)=>f(k)!==W[i]))throw Error('incompatible windows');
   F.push({r3,n4:N3-r3,unreported:span(7).map(i=>f(i+5))});
  }
  if(!F.length)throw Error('missing feasible anonymous run count');
  const range=x=>[Math.min(...x),Math.max(...x)];
  results.push({r10,r11,anonymousRunLengthCountProfiles:F.length,exactLengthThreeRunCountBounds:range(F.map(d=>d.r3)),lengthAtLeastFourRunCountBounds:range(F.map(d=>d.n4)),windowCountBoundsAtUnreportedLengths:span(7).map((i)=>[i+5,range(F.map(d=>d.unreported[i]))]).filter(([k])=>k!==10)});
 }
 C724.push({v,reportedWindowTotals:W,reportedEligibleNumberedRows:Q,exactLengthTwoRunCount:R2,atLeastThreeRunCount:N3,runCountBoundsFromEligibilityAndWindowMargins:results});
}
const chunks=(A,k)=>A.flatMap(run=>span(Math.max(0,run.length-k+1)).map(j=>run.slice(j,j+k).join()));
const alternating=phase=>span(11).map(i=>100+((phase+i)%2));
const H=[[1,2,3,4],alternating(0)],V=[[5,6,7,8],alternating(1)];
const a=chunks(H,10),b=chunks(V,10),c=chunks(H,4),d=chunks(V,4);
if(a.length!==2||b.length!==2||a[0]===b[0]||a[0]!==b[1]||b[0]!==a[1]||d.includes(c[0])||c.includes(d[0]))throw Error('swap example');
const same=span(10).map(i=>i+10);
const other=span(10).map(i=>i+28),third=span(10).map(i=>i+40);
const programVariants=[
 [[same,other],[same,third]],
 [[same,other],[other,same]],
 [[same,same],[same,same]],
 [[alternating(0)],[alternating(0)]],
 [[alternating(0)],[alternating(1)]],
];
const summaries=programVariants.map(([x,y])=>{
 const p=chunks(x,10),q=chunks(y,10),u=chunks(x,11),v=chunks(y,11);
 if(p.length!==2||q.length!==2||!p.includes(q[0])||!q.includes(p[0]))throw Error('frozen two-side success not reproduced');
 return [p[0]===q[0],sum(p.map(s=>q.filter(t=>t===s).length)),u.some(t=>v.includes(t))];
});
const C725={forms:['two disjoint ten runs with different seconds','two disjoint ten runs with swapped order','two disjoint ten runs with same spelling','one eleven run on each side with same phase','one eleven run on each side with opposite phase'],exampleFields:['literal ten first windows equal','exact matching ten-window occurrence pairs','shared eligible literal eleven-word window'],artificialExamples:summaries,ifBothHaveOneElevenRunAndFirstTenWindowsDifferThenSharedTwoWindowTypesRequirePeriodTwo:true,shortFirstWindowNotDeterminedByTenWordAgreement:true,noPhysicalRunRegistrationOrSemanticMatchObserved:true};

const ext=(record,k)=>{
 const bounds=record.runCountBoundsFromEligibilityAndWindowMargins.map(x=>x.windowCountBoundsAtUnreportedLengths.find(v=>v[0]===k)[1]);
 return [Math.min(...bounds.map(x=>x[0])),Math.max(...bounds.map(x=>x[1]))];
};
const [h,v]=C724.map(a=>ext(a,5));const C726={eligibleFiveWordWindowBoundsByHistoricalVersion:[h,v],VMinusHAtLeast:v[0]-h[1],versionWindowsNotIndependentPhysicalLocations:true,theseAreNotFiveWordRetrievalResults:true};
return {C723,C724,C725,C726,independentlyVerifiedManuscriptReadings:0};
}
console.log(JSON.stringify(run(...previous)));
