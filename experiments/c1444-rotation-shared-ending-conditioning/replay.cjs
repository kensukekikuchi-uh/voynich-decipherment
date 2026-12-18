'use strict';
const S5=8473527422593/246568703754240,p=9/1280,S1=S5+p;
const rnd=x=>Math.round(x*1e6)/1e6;
const out={};
for(const Q of [80,128,141]){
 const joint5=(Q*S5/5)**5,joint6=Q*p*joint5;
 out[Q]={YEndingsProbability:[1,Q],expectationsConditional:[rnd(Q*S5),rnd(Q*S1)],fiveConditional:[rnd(Math.max(0,Q*S5-4)),rnd(joint5)],sixConditional:[rnd(Math.max(0,Q*S1-5)),rnd(joint6)]};
}
const N=8473527422593n,D=246568703754240n;
let threshold5=0,threshold6=0,lower5=0,lower6=0;
for(let q=1n;q<=141n;q++){
 const P=(q*N)**5n,B=(5n*D)**5n;
 if(20n*P<=B)threshold5=Number(q);
 if(20n*P*q*9n<=1280n*B)threshold6=Number(q);
 if(!lower5&&20n*q*N>81n*D)lower5=Number(q);
 if(!lower6&&20n*q*(1280n*N+9n*D)>101n*1280n*D)lower6=Number(q);
}
const checks=[];
for(let n=2;n<=6;n++){
 let independentOdds=1, mass=0;
 for(let i=0;i<n;i++){const z=1/(3*n);mass+=z;independentOdds*=1-z;}
 checks.push(1-mass<=independentOdds);
}
const v={
 C1444:{S5Exact:["8473527422593","246568703754240"],extraPairExact:[9,1280],condition:'all shared Y endings retained',YEventProbability:'1/Q',probabilityMeasure:'old artificial rotations by distinct normalized word type'},
 C1445:{conditionalLower5:'max(0,Q*S5-4)',conditionalUpper5:'(Q*S5/5)^5',conditionalLower6:'max(0,Q*S1-5)',conditionalUpper6:'Q*(9/1280)*(Q*S5/5)^5',hypotheticalQ:out,disjointTerminalMassCheck:checks.every(Boolean)},
 C1446:{abstractQThresholdsForUpperAtMostPoint05:[threshold5,threshold6],abstractFirstQWithLowerAbovePoint05:[lower5,lower6],fictionalCasesNeedNotBeAttainableAtSaidQ:true},
 C1447:{actualQKnown:false,independentHeldReading:false,verifiedManuscriptReadings:0}
};
for(const [k,o] of Object.entries(v))console.log(JSON.stringify({[k]:o}));
