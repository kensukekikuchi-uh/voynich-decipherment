'use strict';
const rows=[["ZL",1,14,13,0,0.810798056,0.209030853,null,null],["ZL",2,61,56,12,1.264252866,0.04397787,1.171356837,-0.540460932],["IT",1,53,53,5,0.885877846,0.088704462,0.017543202,1.444895682],["IT",2,169,162,39,1.403780889,-0.011958139,1.245295188,-0.047239188],["RF",1,59,59,6,0.722744077,-0.041944674,0.157428359,-0.507733021],["RF",2,159,155,35,1.168136061,-0.009151705,1.231312239,-0.402863864]];
const round=x=>Number(x.toFixed(9));
const ans=rows.map(([edition,fold,raw,nw,nf,mw,pw,mf,pf])=>{
 const counts={raw,wide:nw,face:nf};
 if(!nf)return {edition,fold,counts,common:[0,0],crossMeans:null};
 return {edition,fold,counts,common:[Math.max(0,nw+nf-raw),Math.min(nw,nf)],wideAdjustedRecomputed:round(mw-pw),narrowAdjustedRecomputed:round(mf-pf),crossMeans:[round(mf-pw),round(mw-pf)],faceMinusWideComponents:[round(mf-mw),round(pf-pw)],...(nw===raw&&nw>nf?{outsideNarrowMarkedMean:round((nw*mw-nf*mf)/(nw-nf)),faceFirstPolicyNegativeIfWideReferenceOnFaceSupportBelow:round(pf-(nw/nf)*(mw-pw))}:{})};
});
const r=rows.find(x=>x[0]==='IT'&&x[1]===1);
const [, , , nw,nf, ,pw, ,pf]=r;
const scalarCompletions=[0,2].map(x=>({wideRefMeanOnFive:x,wideRefMeanOnOther48:round((nw*pw-nf*x)/(nw-nf)),adjustedReferenceSwitchOnFive:round(x-pf)}));
if(ans.filter(x=>x.crossMeans&&x.crossMeans.every(z=>z<0)).length!==1||!(scalarCompletions[0].adjustedReferenceSwitchOnFive<0&&scalarCompletions[1].adjustedReferenceSwitchOnFive>0))throw Error('wrong sign contrast');
console.log(JSON.stringify({ans,illustrativeMatchedReferenceCompletions:scalarCompletions,matchedReferenceEffectOrReadingVerified:false}));
