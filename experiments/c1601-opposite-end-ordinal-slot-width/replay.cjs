'use strict';
// Slot arithmetic only; old aggregate values are constants, no source files.
function positions(){
 const L=5;
 const good=[],terminal=[],examples=[];
 for(let a=0;a<L;a++)for(let b=0;b<L;b++){
  const d=L-1-b-a;
  if(d>0){good.push([a,b,d]); if(b===0)terminal.push(a);}
 }
 let tests=0, signedMatches=0, unsignedMatches=0;
 for(let n=1;n<=10;n++)for(let a=0;a<n;a++)for(let b=0;b<n;b++)for(let d=1;d<n;d++){
  tests++;
  const measured=n-1-a-b;
  if((measured===d)===(n===a+b+d+1))signedMatches++;
  if((Math.abs(measured)===d)===(n===a+b+d+1||n===a+b-d+1))unsignedMatches++;
 }
 for(const n of [5,6])examples.push({n,oppositeEndSeparation:n-1-1-0,sameEndSeparation:2});
 return {fiveLiteralLength:L,orderedOppositeEndOffsets:good,legalFixedLeftHighWithTerminalUnit:terminal,
   numericalIdentityTests:tests,signedMatches,unsignedMatches,
   unsignedTwoWidthFixture:{leftOffset:2,rightOffset:2,gap:1,lengths:[4,6]},
   observedFiveV:8,jointFiveVLower:[5,6],examples,historicalSlotsVerified:false};
}
console.log(JSON.stringify(positions()));
