'use strict';
const rows=[{"branch":"V","edition":"ZL","witness":"main","k":837,"matched":330},{"branch":"V","edition":"ZL","witness":"independent","k":515,"matched":330},{"branch":"V","edition":"IT","witness":"main","k":815,"matched":329},{"branch":"V","edition":"IT","witness":"independent","k":501,"matched":329},{"branch":"V","edition":"RF","witness":"main","k":869,"matched":330},{"branch":"V","edition":"RF","witness":"independent","k":505,"matched":330},{"branch":"U","edition":"ZL","witness":"main","k":976,"matched":330},{"branch":"U","edition":"ZL","witness":"independent","k":548,"matched":330},{"branch":"U","edition":"IT","witness":"main","k":879,"matched":330},{"branch":"U","edition":"IT","witness":"independent","k":509,"matched":330},{"branch":"U","edition":"RF","witness":"main","k":885,"matched":330},{"branch":"U","edition":"RF","witness":"independent","k":505,"matched":330}];
const factor=[1n],lg=[0];
for(let n=1;n<=359;n++){factor.push(factor.at(-1)*BigInt(n));lg.push(lg.at(-1)+Math.log2(n));}
function isLargeEnough(n,k,B,exact){
 const g=1+Math.floor(B/n),X=B-n*(g-1);
 if(!exact)return k*g*(g+1)<=(n*(g+1)-X)*lg[g]+g*X*Math.log2(g+1);
 return (1n<<BigInt(k*g*(g+1)))<=factor[g]**BigInt(n*(g+1)-X)*BigInt(g+1)**BigInt(g*X);
}
function bound(n,k){
 let lo=0,hi=n*(n-1)/2;
 while(lo<hi){const m=(lo+hi)>>1;if(isLargeEnough(n,k,2*m,false))hi=m;else lo=m+1;}
 let B=2*lo;
 while(!isLargeEnough(n,k,B,true))B+=2;
 while(B>0&&isLargeEnough(n,k,B-2,true))B-=2;
 return B;
}
const out={
 C1448:{extraPairs:'sum(g*(g-1))',rowWeightedGroupSizeMean:'1+B/M',bitsPerRowFunction:'log2(g!)/g'},
 C1449:rows.map(r=>{const m=r.matched,B=bound(m,r.k);return {...r,additionalPossiblePairsLower:B,totalPossiblePairsLower:m+B};}),
 C1450:{boundIsNecessaryNotAttainedByClaim:true,everyPairMayHaveADifferentOptimalWitness:true,doNotCombineDifferentWitnessPartitions:true,independentlyVerifiedManuscriptReadings:0}
};
for(const [k,v] of Object.entries(out))console.log(JSON.stringify({[k]:v}));
