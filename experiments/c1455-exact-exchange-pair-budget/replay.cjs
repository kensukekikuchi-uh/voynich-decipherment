'use strict';
const rows=[{"branch":"V","edition":"ZL","witness":"main","k":837,"matched":330},{"branch":"V","edition":"ZL","witness":"independent","k":515,"matched":330},{"branch":"V","edition":"IT","witness":"main","k":815,"matched":329},{"branch":"V","edition":"IT","witness":"independent","k":501,"matched":329},{"branch":"V","edition":"RF","witness":"main","k":869,"matched":330},{"branch":"V","edition":"RF","witness":"independent","k":505,"matched":330},{"branch":"U","edition":"ZL","witness":"main","k":976,"matched":330},{"branch":"U","edition":"ZL","witness":"independent","k":548,"matched":330},{"branch":"U","edition":"IT","witness":"main","k":879,"matched":330},{"branch":"U","edition":"IT","witness":"independent","k":509,"matched":330},{"branch":"U","edition":"RF","witness":"main","k":885,"matched":330},{"branch":"U","edition":"RF","witness":"independent","k":505,"matched":330}];
const search=(rows, scale)=>{
const M=330,C=3000, limit=1+Math.floor(Math.sqrt(2*C))+1, W=C+1,NEG=-1000000000;
const lo=new Int32Array((M+1)*W),hi=new Int32Array((M+1)*W),path=new Uint8Array((M+1)*W);
lo.fill(NEG);hi.fill(NEG);lo[0]=0;hi[0]=0;
let fact=1n;const a=[0],b=[0];
for(let g=1;g<=limit;g++){
 fact*=BigInt(g);
 const exactPow=fact**BigInt(scale);
 a[g]=exactPow.toString(2).length-1;
 b[g]=a[g]+ +((exactPow&(exactPow-1n))!==0n);
}
for(let n=1;n<=M;n++){
 const dst=n*W;
 for(let g=1;g<=n;g++){
  const c0=g*(g-1)/2;
  if(c0>C)break;
  const src=(n-g)*W;
  for(let c=c0;c<=C;c++){
   const a0=lo[src+c-c0],b0=hi[src+c-c0];
   if(a0!==NEG&&a0+a[g]>lo[dst+c]){lo[dst+c]=a0+a[g];path[dst+c]=g;}
   if(b0!==NEG&&b0+b[g]>hi[dst+c])hi[dst+c]=b0+b[g];
  }
 }
}
function groups(n,c){
 const h={};
 while(n){const g=path[n*W+c];if(!g)throw Error('no stored witness');h[g]=(h[g]||0)+1;n-=g;c-=g*(g-1)/2;}
 return h;
}
return rows.map(row=>{
 const n=row.matched,k=row.k,T=k*scale, offset=n*W;
 let low=0,upp=0;
 while(low<=C&&hi[offset+low]<T)low++;
 while(upp<=C&&lo[offset+upp]<T)upp++;
 if(upp>C||low>C)throw Error('budget extension needed');
 return {bLow:low*2,bUpp:upp*2,groups:groups(n,upp),k,n,candidates:(upp-low)};
});};
const result=search(rows,4096);
const out=result.map((b,i)=>{
 const r=rows[i];if(b.bLow!==b.bUpp||b.n!==r.matched||r.k!==b.k)throw Error('gap between certificates');
 let product=1n,N=0,B=0;
 for(const [g,count] of Object.entries(b.groups)){
  let gf=1n;for(let k=1;k<=+g;k++)gf*=BigInt(k);
  product*=gf**BigInt(count);N+=+g*count;B+=+g*(g-1)*count;
 }
 if(N!==b.n||B!==b.bUpp||product<(1n<<BigInt(b.k)))throw Error('invalid constructive certificate');
 return {...r,exactAbstractAdditionalPairMinimum:b.bUpp,exampleGroupMultiplicity:b.groups};
});
for(const [name,val] of Object.entries({C1455:{scale:4096,certificates:'lower and upper sums of factorial log units, verified with exact BigInts'},C1456:out,C1457:{thinksAbstractPatternsAreHistorical:false,actualAssignmentEdgeMembershipKnown:false,verifiedManuscriptReadings:0}}))console.log(JSON.stringify({[name]:val}));
