'use strict';
function choose(n,k){if(k<0||k>n)return 0;let z=1;for(let j=1;j<=k;j++)z=z*(n-j+1)/j;return Math.round(z);}
const pc=n=>{let c=0;for(;n;n&=n-1)c++;return c;};
function maskCounts(b){
 const out=new Map(), n=29;
 for(let i=0;i<n;i++)for(let j=i+1;j<n;j++)for(let k=j+1;k<n;k++){
  let seen=0;for(let l=0;l<n;l++)if(l!==i&&l!==j&&l!==k)seen|=1<<(l%b);
  const f=((1<<b)-1)^seen;out.set(f,(out.get(f)||0)+1);
 }
 return out;
}
function row(b){
 const k=b-19, H=maskCounts(b),offs=[];
 for(let offset=0;offset<b;offset++){
  const freq=Array(b).fill(0);for(let i=0;i<24;i++)freq[(i+offset)%b]++;
  let total=0;
  for(const [S,n1] of H){
   let c=0;
   for(let t=S;t;t=(t-1)&S){
    const r=pc(t);if(r<k)continue;
    let q=0;for(let j=0;j<b;j++)if(t>>j&1)q+=freq[j];
    c+=(-1)**(r-k)*choose(r-1,k-1)*choose(24-q,5-q);
   }
   if(c<0||c>choose(24,5))throw Error('invalid count');
   total+=n1*c;
  }
  offs.push(total);
 }
 return {base:b,sameOffset:offs[0],range:[Math.min(...offs),Math.max(...offs)],byOffset:offs};
}
const old={
 C1480:{nominal:[29,24],admitted:[26,19],omissions:[3,5],commonResidueCapacity:19,omissionPairUniverse:choose(29,3)*choose(24,5)},
 C1481:{commonOmittedResiduesRequired:'base−19',counts:[20,21,22].map(row)},
 C1482:{base22SameStartSpecificCount:choose(15,3)*choose(21,2),base22ValidSecondPanelCountsGivenFirstMaskAndOverlapWithDoubles:[0,1,2].map(z=>choose(21-z,2-z))},
 C1483:{requiresSameDigitMapAcrossPanels:true,supportedHistoricalOrdinalAlignment:false,actualOmissionsKnown:false,verifiedManuscriptReadings:0}
};
for(const [id,v] of Object.entries(old))console.log(JSON.stringify({[id]:v}));
