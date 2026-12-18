'use strict';
const pop=x=>x.toString(2).replaceAll('0','').length;
const set=(n)=>Array.from({length:n},(_,i)=>i);
const sum=x=>x.reduce((a,b)=>a+b,0);
const cols=(v,b)=>set(b).map(i=>v.filter(j=>j&(1<<i)).length);
const slotOnly=set(7), generalized=[0,1,2,4,8,16,3,5,9,17,28,26,22,14];
const minimalFour=sum(set(16).map(pop).sort((a,b)=>a-b).slice(0,14));
if(String(cols(slotOnly,3))!=='3,3,3'||String(cols(generalized,5))!=='5,5,5,5,5'||
 new Set(generalized).size!==14||minimalFour!==25)throw Error('invalid design');
console.log(JSON.stringify({pooledCompatibleSlots:7,knownTypes:14,minSlotOnlyBits:3,slotOnlySignatures:slotOnly,dualWorstProfileBaseCounts:{2:7,3:7},fourAnchorsAvailableMemberships:20,minMembershipForFourBitsWithFourteenDistinct:minimalFour,jointUniversalFixedAnchorCountUnderHypotheticalDesign:5,fiveAnchorSignatures:generalized,actualAnchorSlotKeyOrReadingVerified:false}));
