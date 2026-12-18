'use strict';
const C=(n,k)=>{if(k<0||k>n)return 0;let z=1;for(let j=1;j<=k;j++)z=z*(n-j+1)/j;return Math.round(z);};
const a0=0,aN=29,bN=24;
function common(b,t){
 const out=[];
 for(let x=Math.max(0,t);x+b<=Math.min(28,t+23);x++)out.push(x);
 return out;
}
const mod=(j,b)=>((j%b)+b)%b;
const out=[];
for(let t=-1;t<=6;t++){
 const b=22,yy=common(b,t),Y=yy.map(x=>mod(x,b));
 let marked=0,unmarked=0,all=0;
 for(let i=7;i<=21;i++)for(let j=i+1;j<=21;j++)for(let k=j+1;k<=21;k++){
  const S=new Set([i,j,k]);
  if(Y.some(x=>S.has(x)))throw Error('shared double cannot be first panel singleton');
  let required=0;for(let x=t;x<t+bN;x++)required+=S.has(mod(x,b));
  const avail=bN-required, choose=5-required;
  marked+=Y.length*C(avail-2,choose);
  unmarked+=Y.length*C(avail-2,choose)-(Y.length===2?C(avail-4,choose):0);
  all+=C(avail,choose);
 }
 out.push({relativeOrigin:t,commonPairs:yy.length,allCapacityMaskPairs:all,markedPairs:marked,maskPairsWithAtLeastOneSharedDouble:unmarked});
}
const result={
 C1494:{oldVYEndingTypesOfLengthAtLeast3:2,tripleSlotHighDigitNonfinal:true,observedDoubleYBothPanelsIsAnUnscoredAssumption:true},
 C1495:{necessaryRelativeOrigin:'b-23 <= delta <= 28-b',bounds:[20,21,22].map(b=>[b-23,28-b]),ifBothYDoubleSupportsSameHighValues:true},
 C1496:{degreeCountsUnderBase22AndMarkedDigitNotYetKnown:out},
 C1497:{interpretation:'the two shared rank values would have the same terminal spelling at each corresponding high digit, under the fixed higher place and two long Y-ending type bound',doesNotTellWhichUnknownYValue:true},
 C1498:{realYOccurrenceCountsKnown:false,absoluteOriginsOrRankOrderKnown:false,verifiedManuscriptReadings:0}
};
for(const [k,v] of Object.entries(result))console.log(JSON.stringify({[k]:v}));
