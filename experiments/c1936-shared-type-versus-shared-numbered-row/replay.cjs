"use strict";
function run(){
 const summarize=(h,v,u)=>({both:h+v-u,onlyH:u-v,onlyV:u-h,union:u});
 const old=summarize(114,117,128),wide=summarize(187,181,215),shifts=[];
 for(let a=0;a<=old.onlyH;a++)for(let b=0;b<=old.onlyV;b++){
  const freshBoth=wide.both-old.both-a-b,freshH=wide.onlyH-(old.onlyH-a),freshV=wide.onlyV-(old.onlyV-b);
  if(freshBoth<0||freshH<0||freshV<0||freshBoth+freshH+freshV!==wide.union-old.union)throw Error('invalid');
  if(freshBoth+freshH+b!==187-114||freshBoth+freshV+a!==181-117)throw Error('wrong marginals');
  shifts.push([a,b,freshBoth,freshH,freshV]);
 }
 const Z=j=>[Math.min(...shifts.map(v=>v[j])),Math.max(...shifts.map(v=>v[j]))];
 return {old,wide,sameRowStrictTypes:102,commonStrictTypesWithoutAnySharedRow:old.both-102,newSharedTotal:wide.both-old.both,freshUnion:wide.union-old.union,shifts:{strictHOnlyToBoth:Z(0),strictVOnlyToBoth:Z(1),notStrictEitherToBothFragments:Z(2),notStrictEitherToOnlyHFragments:Z(3),notStrictEitherToOnlyVFragments:Z(4)},abstractJointConfigurations:shifts.length,strictDisagreeingTypeRowMembershipsAtLeast:old.onlyH+old.onlyV+2*(old.both-102),distinctStrictDifferingRowsAtLeast:old.both>102?2:0,physicalCoLocationObserved:false};
}
console.log(JSON.stringify(run()));
