"use strict";
function run(){
 const share=24,target=10,capacity=19,states=[];
 for(let u=0;u<=1;u++)for(let a=0;a<=share;a++)for(let b=0;b+a<=share;b++){
 if(u+2*a+3*b!==target)continue;states.push({pairDisagrees:!!u,twoVersusOneTriples:a,threeDistinctTriples:b,fullConsensusTriples:share-a-b,compatibleWithCapacityAlone:share-a-b<=capacity});}
 const survivor=states.filter(x=>x.compatibleWithCapacityAlone);
 if(survivor.length!==1||survivor[0].twoVersusOneTriples!==5)throw Error('gate');
 const conditionalCases=[];
 for(const pairHV of [0,1])for(let UOutlier=0;UOutlier<=5;UOutlier++){
  conditionalCases.push({pairHV:!!pairHV,UOutlier,HVWholeLabelAgreements:19+UOutlier+pairHV,droppedByUnanimity:UOutlier+pairHV});
 }
 return {states,conditionalCases,unanimousNineteenEndingsKnownDistinct:false,HUVPhysicalIndependenceAssumed:false,readingsVerified:0};
}
console.log(JSON.stringify(run()));
