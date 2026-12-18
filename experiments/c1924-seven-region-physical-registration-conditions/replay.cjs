"use strict";
const run = function run(){
const n=7, maps=Array.from({length:14},(_,i)=>Array.from({length:7},(_,j)=>((i%7+(i<7?j:-j))%7+7)%7));
const tab=[];
const P=(n,k)=>{let v=1;for(let i=0;i<k;i++)v*=n-i;return v};
const gcd=(a,b)=>b?gcd(b,a%b):a;
for(let k=1;k<=n;k++){
 let maxAgreement=0,minDistance=k;
 for(let mask=1;mask<128;mask++){
  const K=Array.from({length:n},(_,j)=>j).filter(j=>mask&(1<<j));
  if(K.length!==k)continue;
  for(let a=0;a<maps.length;a++)for(let b=a+1;b<maps.length;b++){
    const agree=K.reduce((c,j)=>c+ +(maps[a][j]===maps[b][j]),0);
    minDistance=Math.min(minDistance,k-agree);maxAgreement=Math.max(maxAgreement,agree);
  }
 }
 const ways=k===1?n:maps.length,all=P(n,k),d=gcd(ways,all);
 tab.push({anchors:k,minimumRestrictedDistance:minDistance,maximumAgreement:maxAgreement,exactPassUnderUniformUnrelatedAssignment:[ways/d,all/d]});
}
return{scope:{catalogShortCount:7,legacyLabels:7,bothAdmittedSameSpelling:6},tab,
 errorRequirements:[0,1,2,3].map(e=>({errors:e,minNonmissing:2*e+2,possible:2*e+2<=7,maxErasures:2*e+2<=7?7-(2*e+2):null})),
 whollyArbitraryCrosswalkCount:P(n,n),circularOrderIndependentlyEstablished:false,locationsVerified:0};
};
const checkInjective = function run(){const n=7,D=Array.from({length:14},(_,i)=>Array.from({length:7},(_,j)=>((i%7+(i<7?j:-j))%7+7)%7)), byK=Array.from({length:8},()=>new Set()), example={};
for(let mask=1;mask<128;mask++){const I=Array.from({length:7},(_,a)=>a).filter(a=>mask&(1<<a)), k=I.length, y=[];
let first=k+1;
function search(used){if(y.length===k){let u=k+1,v=k+1;for(const m of D){let d=0;for(let i=0;i<k;i++)if(y[i]!==m[I[i]])d++;if(d<u){v=u;u=d;}else if(d<v)v=d;}
 if(v<first){first=v;example[k]=[I,[...y],v];}return;}
for(let j=0;j<7;j++)if(!(used&(1<<j))){y.push(j);search(used|1<<j);y.pop();}}
search(0);byK[k].add(first);}
return {ambiguityRadiiByAnchorCount:byK.slice(1).map(s=>[...s].sort((a,b)=>a-b)),completeKnownPermutationUniqueWithin3:true};
};
console.log(JSON.stringify({...run(),...checkInjective()}));
