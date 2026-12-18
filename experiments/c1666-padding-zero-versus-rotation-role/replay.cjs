'use strict';
// Pure frozen-anonymous arithmetic, no reads.
function verify(){
 const gcd=(a,b)=>{a=a<0n?-a:a;while(b)[a,b]=[b,a%b];return a;};
 const R=(a,b)=>{const g=gcd(a,b);return [a/g,b/g];};
 const mul=(a,b)=>R(a[0]*b[0],a[1]*b[1]);
 const pow=(a,m)=>R(a[0]**BigInt(m),a[1]**BigInt(m));
 const less=(a,b)=>a[0]*b[1]<a[1]*b[0];
 const S1=[2041442724173n,49313740750848n],S5=[8473527422593n,246568703754240n];
 const p=R(S1[0]*S5[1]-S5[0]*S1[1],S1[1]*S5[1]);
 const avg=R(S5[0],5n*S5[1]);
 // For base >= 30 the same 0..29 ranks have one canonical digit.
 let outs=[];
 for(let base=2;base<=30;base++) for(let rank=0;rank<=29;rank++){
  let n=rank,d=0,z=0;do{d++;if(n%base!==0)z++;n=Math.floor(n/base);}while(n);
  // Two added zeros are the highest possible factor of any padding length >= 2.
  for(const added of [1,2])if(4*z>3*(d+added))outs.push({base,rank,added,factor:[z,d+added]});
 }
 if(JSON.stringify(outs)!=='[{"base":2,"rank":15,"added":1,"factor":[4,5]}]')throw Error('unexpected exception');
 const paddedTypesAtLeast=48-30;
 const profile=[['base_ge_3',pow([3n,4n],paddedTypesAtLeast)],['base_2',mul([4n,5n],pow([3n,4n],paddedTypesAtLeast-1))]];
 const rows=profile.map(([scope,x])=>({scope,upper:x.map(String),approx:Number(x[0])/Number(x[1]),excludesOmittedStandingRoleAsLiteralZero:less(x,p),forcesAtLeastOneRetainedRoleNotZero:less(x,avg)}));
 return {paddedTypesAtLeast,omittedTerm:p.map(String),retainedAverage:avg.map(String),outs,rows,positiveStandingCandidatesExcludedAsLiteralZeroAtLeast:rows.every(r=>r.excludesOmittedStandingRoleAsLiteralZero&&r.forcesAtLeastOneRetainedRoleNotZero)?2:0,documentGlyphOrZeroIdentityVerified:false};
}
console.log(JSON.stringify(verify()));
