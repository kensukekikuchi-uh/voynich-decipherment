'use strict';
// The words below are invented fixtures, not source or candidate material.
const q='abcdef';
const grams=w=>Array.from({length:Math.max(0,w.length-2)},(_,i)=>w.slice(i,i+3));
function assess(corpus) {
 const stem=w=>{if(w===q)return true;let p=0;while(p<w.length&&p<q.length&&w[p]===q[p])p++;return p>=4&&q.length-p<=2&&w.length-p<=2;};
 const cand=corpus.flatMap((W,j)=>W.some(stem)?[j]:[]);
 const exact=corpus.flatMap((W,j)=>W.includes(q)?[j]:[]);
 function evidence(P){
   const G=P.map(W=>new Set(W.flatMap(grams)));
   return [...new Set(grams(q))].map(x=>[x,G.flatMap((g,j)=>g.has(x)?[j]:[])])
     .filter(([,n])=>n.length===1).map(([x,n])=>[x,n[0]]);
 }
 function unanimous(list){const C=new Set(list.map(x=>x[1]));return C.size===1?[...C][0]:null;}
 const e=evidence(corpus),index=unanimous(e);
 const frozen= index!==null&&cand.length>1&&cand.includes(index)?index:null;
 const sliced=corpus.map(W=>W.filter(w=>!stem(w)));
 const survived= frozen!==null&&e.some(([g,j])=>j===frozen&&sliced[j].some(w=>grams(w).includes(g)));
 return {exactSize:exact.length,Ssize:cand.length,Tunmasked:index,Tgated:frozen,
   holdsUnderFrozenTokenMask:survived,unsafeReindexT:unanimous(evidence(sliced))};
}
function bounds(){
 return Array.from({length:3},(_,k)=>Array.from({length:4},(_,s)=>({
  k,s,ties:25+s,maximumAdditionalCorrect:14-k,maximumAfterExactFirst:9-k,maximumWrong:9+s,maxReturned:14+s,maxReturnedAfterExactFirst:9+s,
  guaranteedTAbstentionsOnTies:11
 }))).flat();
}
function compute(){
 const fixtures=[
  [['abcdeq','zzzzz'],['abcdsx','zzzzz']],
  [['abcdeq','xcdey'],['abcdsx','zzzzz']],
  [['abcdsx','xcdey'],['abcdeq','zzzzz']]
 ];
 return {marginalBounds:bounds(),
  artificialCases:fixtures.map((c,i)=>({case:['onlyTriggerSupportsWinner','unmaskedTokenSupportsWinner','reindexCreatesWinner'][i],...assess(c)})),
  upperEligibleSuffixPositionsByTitleLength:[4,5,6,7,8].map(L=>[L,L-Math.max(4,L-2)]),
  observedTieRescueCount:null,observedMaskedRescueCount:null};
}
console.log(JSON.stringify(compute()));
