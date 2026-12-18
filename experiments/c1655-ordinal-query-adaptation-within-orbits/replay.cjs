'use strict';
// Artificial ordinal-question budgets from pinned anonymous factorial minima.
const input=[{"branch":"V","edition":"ZL","witness":"main","k":837,"matched":330},{"branch":"V","edition":"ZL","witness":"independent","k":515,"matched":330},{"branch":"V","edition":"IT","witness":"main","k":815,"matched":329},{"branch":"V","edition":"IT","witness":"independent","k":501,"matched":329},{"branch":"V","edition":"RF","witness":"main","k":869,"matched":330},{"branch":"V","edition":"RF","witness":"independent","k":505,"matched":330},{"branch":"U","edition":"ZL","witness":"main","k":976,"matched":330},{"branch":"U","edition":"ZL","witness":"independent","k":548,"matched":330},{"branch":"U","edition":"IT","witness":"main","k":879,"matched":330},{"branch":"U","edition":"IT","witness":"independent","k":509,"matched":330},{"branch":"U","edition":"RF","witness":"main","k":885,"matched":330},{"branch":"U","edition":"RF","witness":"independent","k":505,"matched":330}];
function verify(input){
 const N=330,cap=4400,scale=4096;
 const merge=g=>{if(g<2)return 0;const h=Math.ceil(Math.log2(g));return g*h-2**h+1;};
 const save=g=>g*(g-1)/2-merge(g);
 const gs=[];let fac=1n;
 for(let g=1;g<=N;g++){
   fac*=BigInt(g);const c=save(g);if(c>cap)break;
   const pow=fac**BigInt(scale),lo=pow.toString(2).length-1;
   gs.push({g,c,fac,lo,hi:lo+Number((pow&(pow-1n))!==0n)});
 }
 const low=Array.from({length:N+1},()=>new Int32Array(cap+1).fill(-1));
 const high=Array.from({length:N+1},()=>new Int32Array(cap+1).fill(-1));
 const back=Array.from({length:N+1},()=>new Int16Array(cap+1));
 low[0][0]=0;high[0][0]=0;
 for(let n=1;n<=N;n++) for(const z of gs){
   if(z.g>n)break;
   const a=low[n-z.g],b=high[n-z.g],l=low[n],h=high[n],m=back[n];
   for(let j=z.c;j<=cap;j++){
      const i=j-z.c;
      if(b[i]<0)continue;
      if(a[i]>=0&&a[i]+z.lo>l[j]){l[j]=a[i]+z.lo;m[j]=z.g;}
      if(b[i]+z.hi>h[j])h[j]=b[i]+z.hi;
   }
 }
 const rows=input.map(r=>{
   const n=r.matched,t=r.k*scale;
   const possible=high[n].findIndex(a=>a>=t);
   const certified=low[n].findIndex(a=>a>=t);
   if(possible!==certified||possible<0)throw Error('interval missed');
   let k=n,c=certified,actual=1n;
   while(k){
     const g=back[k][c];if(!g)throw Error('missing');
     const z=gs[g-1];actual*=z.fac;k-=g;c-=z.c;
   }
   if(c||actual<(1n<<BigInt(r.k)))throw Error('proof');
   return {...r,minimumGuaranteedSaving:certified,globalMergeUpper:merge(n)};
 });
 return {rows,observedRealRankOrder:false,archiveWidths:{budget:cap,scale},syntheticQuestionScope:'within-exchange-group only'};
}
console.log(JSON.stringify(verify(input)));
