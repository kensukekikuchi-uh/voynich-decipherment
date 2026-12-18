'use strict';
const feasible=[[0,1],[0,2],[1,0],[1,1],[1,2],[2,0],[2,1],[2,2],[3,0],[3,1],[3,2]];
function g(a,b){return b?g(b,a%b):a;}
const rat=(a,b)=>{const k=g(a,b);return [a/k,b/k];};
function r(a){return [Math.min(...a),Math.max(...a)];}
const modes=[('relaxed'),('evenPriority'),('fullPriority')],correct=[42,45,47],byWorld=feasible.map(([w,a])=>[w,w,w+a]);
const errors=modes.map((_,j)=>byWorld.map(row=>row[j]));
const precision=errors.map((e,j)=>{const [lo,hi]=r(e),t=correct[j];return [rat(t,t+hi),rat(t,t+lo)];});
const pen=[0,0.5,1,1.5,2,3];
const cmp=pen.map(lambda=>{
 const a=feasible.map(([w,e])=>[45-lambda*w,47-lambda*(w+e)]);
 const worst=[0,1].map(j=>Math.min(...a.map(z=>z[j])));
 const regret=[0,1].map(j=>Math.max(...a.map(z=>Math.max(...z)-z[j])));
 return {lambda,fullMinusEvenRange:r(a.map(([m,n])=>n-m)),worstNetEvenFull:worst,maxRegretEvenFull:regret};
});
const order=(a,b)=>a[0]*b[1]-b[0]*a[1];
for(const [w,a] of feasible){
 const d=order([47,47+w+a],[45,45+w]);
 if((d>0)!==(a===0))throw Error('precision ranking');
}
const out={
 C1414:{policyCorrect:correct,correctOddEven:[[24,18],[24,21],[26,21]],additionalWrongEvenPriority:0,additionalWrongFull:r(feasible.map(x=>x[1]))},
 C1415:{modes,wrongAnswers:errors.map(r),precisionBounds:precision},
 C1416:{sameSOnlyPredictionsRetainedByEvenPolicy:true,sameEvenPolicyPredictionsRetainedByFullPolicy:true,fullMinusEvenNet:'2-lambda*a',fullMaximinRewardUpTo:[1,1],fullMinimaxRegretUpTo:[2,1],examples:cmp},
 C1417:{fullAllowedByHardWrongCapIfAtLeast:Math.max(...errors[2]),evenPolicyAllowedByHardWrongCapIfAtLeast:Math.max(...errors[1]),scoringAssumesCorrectRewardOneWrongCostLambdaAbstentionZero:true},
 C1418:{postHocCohortPolicy:true,independentTransferVerified:false,manuscriptReadings:0}
};
for(const [k,v] of Object.entries(out))console.log(JSON.stringify({[k]:v}));
