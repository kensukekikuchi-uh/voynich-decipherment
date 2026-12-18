'use strict';
const rows=[{"branch":"V","edition":"ZL","witness":"main","k":837,"matched":330},{"branch":"V","edition":"ZL","witness":"independent","k":515,"matched":330},{"branch":"V","edition":"IT","witness":"main","k":815,"matched":329},{"branch":"V","edition":"IT","witness":"independent","k":501,"matched":329},{"branch":"V","edition":"RF","witness":"main","k":869,"matched":330},{"branch":"V","edition":"RF","witness":"independent","k":505,"matched":330},{"branch":"U","edition":"ZL","witness":"main","k":976,"matched":330},{"branch":"U","edition":"ZL","witness":"independent","k":548,"matched":330},{"branch":"U","edition":"IT","witness":"main","k":879,"matched":330},{"branch":"U","edition":"IT","witness":"independent","k":509,"matched":330},{"branch":"U","edition":"RF","witness":"main","k":885,"matched":330},{"branch":"U","edition":"RF","witness":"independent","k":505,"matched":330}], adaptive=[2051,810,1939,775,2222,784,2919,903,2287,795,2310,784];
const abstractSolve=(rows, scale, kind)=>{
const M=330,C=kind===2?6200:5600, limit=90, W=C+1,NEG=-1000000000; const cost=(g)=>g===1?0:kind===0?(g-1)**2:kind===1?(g-1)**2+1:g*g-1;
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
  const c0=cost(g);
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
 while(n){const g=path[n*W+c];if(!g)throw Error('no stored witness');h[g]=(h[g]||0)+1;n-=g;c-=cost(g);}
 return h;
}
return rows.map(row=>{
 const n=row.matched,k=row.k,T=k*scale, offset=n*W;
 let low=0,upp=0;
 while(low<=C&&hi[offset+low]<T)low++;
 while(upp<=C&&lo[offset+upp]<T)upp++;
 if(upp>C||low>C)throw Error('budget extension needed');
 return {bLow:low,bUpp:upp,groups:groups(n,upp),k,n,candidates:(upp-low)};
});};
const modes=['truthfulPrefixed','oneKnownMissingPrefixed','oneUnknownErrorPrefixed'];
const c=(kind,g)=>g===1?0:kind===0?(g-1)**2:kind===1?(g-1)**2+1:g*g-1;
const all=modes.map((mode,kind)=>{
 const sol=abstractSolve(rows,4096,kind);
 return sol.map((z,j)=>{
  if(z.bLow!==z.bUpp||rows[j].matched!==z.n||rows[j].k!==z.k)throw Error('uncertified abstract threshold');
  let size=0,cost=0,product=1n;
  for(const [g,count] of Object.entries(z.groups)){
   let fact=1n;for(let t=1;t<=+g;t++)fact*=BigInt(t);
   product*=fact**BigInt(count);size+=+g*count;cost+=c(kind,+g)*count;
  }
  if(size!==z.n||cost!==z.bUpp||product<(1n<<BigInt(z.k)))throw Error('invalid constructive example');
  return {questions:z.bUpp,exampleGroupMultiplicity:z.groups};
 });
});
const out={
 C1458:{scope:'one candidate truth belongs to the certified orbit; atomic yes/no about one interval-index cell at a time',fixedTruthfulPerNontrivialGroup:'(g-1)^2',fixedKnownMissingPerNontrivialGroup:'(g-1)^2+1',fixedUnknownErrorPerNontrivialGroup:'g^2-1',adaptiveTruthfulPerNontrivialGroup:'g(g-1)/2'},
 C1459:rows.map((r,i)=>({...r,truthfulAdaptiveLower:adaptive[i],...Object.fromEntries(modes.map((m,k)=>[m,all[k][i]]))})),
 C1460:{absoluteTruthBelongsToOrbitEstablished:false,singleGlobalFaultModel:true,fixedAtomicQuestionsAreDistinct:true,independentlyVerifiedManuscriptReadings:0}
};
for(const [k,v] of Object.entries(out))console.log(JSON.stringify({[k]:v}));
