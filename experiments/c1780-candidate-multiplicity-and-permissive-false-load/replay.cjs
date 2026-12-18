'use strict';
const literal=[32,11,2,32,18],anagram=[32,11,2,32,20],literalMissWrong=[2,2], U=[0,72,5,0,5135], UMissWrong=2181;
function lo(n,E,h){return Math.max(0,Math.ceil((E-h*n)/(76-h)));}
function witness(n,E,h){
 const k=lo(n,E,h);
 let w=Array(n).fill(h);
 if(k){
   let rem=E-n*h;
   for(let i=0;i<k;i++){const extra=Math.min(76-h,rem);w[i]+=extra;rem-=extra;}
   if(rem)throw Error('insufficient high capacity');
 }else{
   const base=Math.floor(E/n),extra=E%n;
   w=Array.from({length:n},(_,i)=>base+Number(i<extra));
 }
 if(w.reduce((s,v)=>s+v,0)!==E||w.some(x=>x<1||x>76)||w.filter(x=>x>h).length!==k)throw Error('not a scalar witness');
 return k;
}
const wrongMiss=UMissWrong, wrongHit=U[4]-wrongMiss;
const rows=[38,60,65,68].map(threshold=>{const miss=witness(34,wrongMiss,threshold),hit=witness(43,wrongHit,threshold);return{threshold,miss,hit,combined:miss+hit,unstratified:lo(77,U[4],threshold)};});
if(String(literal.slice(0,4))!==String(anagram.slice(0,4))||literalMissWrong[0]!==literalMissWrong[1])throw Error('invalid nested counts');
const joint=Array.from({length:6},(_,s)=>{const w=[...Array(s).fill(1),...Array(10-2*s).fill(38),...Array(23+s).fill(76),53-s];
 const lo=Math.ceil((2181-34*38+37*s)/38);
 if(w.length!==34||w.reduce((a,b)=>a+b,0)!==2181||w.filter(x=>x>38).length!==lo)throw Error('wrong singleton tradeoff');
 return {wrongSingletons:s,over38AmongLiteralMissesAtLeast:lo,over38OfAllAtLeast:lo+35};});
console.log(JSON.stringify({newAnagramWrongEdgesWithinPreviouslyAmbiguousOwnHits:anagram[4]-literal[4],unchangedQueryCategories:literal.slice(0,4),literalMissWrong,wrongEdgesU:{all:U[4],literalMiss:wrongMiss,literalHit:wrongHit},rows,jointSingletonBurden:joint,measuredQueryIdentitiesOrManuscriptReadingVerified:false}));
