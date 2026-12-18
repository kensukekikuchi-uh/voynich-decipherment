'use strict';
// Rows: n, measured mean, nQ, Q-supported measured mean, Q reference mean,
// nF, F-supported measured mean, F reference mean. Means were archived to 1e-9.
const data={"ZL":[[14,0.717740602,13,0.810798056,0.209030853,0,null,null],[61,1.336167285,56,1.264252866,0.04397787,12,1.171356837,-0.540460932]],"IT":[[53,0.885877846,53,0.885877846,0.088704462,5,0.017543202,1.444895682],[169,1.383626395,162,1.403780889,-0.011958139,39,1.245295188,-0.047239188]],"RF":[[59,0.722744077,59,0.722744077,-0.041944674,6,0.157428359,-0.507733021],[159,1.152022271,155,1.168136061,-0.009151705,35,1.231312239,-0.402863864]]};
const rnd=x=>Math.round(x*1e6)/1e6;
const comp=(n,m,k,t)=>n===k?null:rnd((n*m-k*(t??0))/(n-k));
const raw={},both={},conditional={};
for(const [key,folds] of Object.entries(data)){
 raw[key]=[];both[key]=[];conditional[key]=[];
 for(const [nt,mt,nq,mq,rq,nf,mf,rf] of folds){
  raw[key].push({all:nt,face:nf,faceRaw:mf===null?null:rnd(mf),notFaceRaw:comp(nt,mt,nf,mf),notQuire:nt-nq,notQuireRaw:comp(nt,mt,nq,mq)});
  const lower=Math.max(0,nf+nq-nt),upper=nf;
  both[key].push({inBoth:[lower,upper],fSubsetQFromCounts:lower===nf});
  conditional[key].push(nf?{
   ifFSubsetQ:{nQuireNotFace:nq-nf,rawQuireNotFace:comp(nq,mq,nf,mf)},deltaMeasured:rnd(mf-mq),deltaReference:rnd(rf-rq),deltaAdjusted:rnd((mf-rf)-(mq-rq))}:null);
 }
}
const [nt,mt,nq,mq,rq,nf,mf,rf]=data.IT[0];
const choices=[-0.5,0.5,2].map(refQuireOnFace=>({
 refQuireOnFace,
 refQuireOnComplement:rnd((nq*rq-nf*refQuireOnFace)/(nq-nf)),
 adjustedQuireOnFace:rnd(mf-refQuireOnFace),
 fixedFaceChangeWhenUsingFaceRef:rnd(refQuireOnFace-rf)
}));
const out={
 C1389:raw,
 C1390:both,
 C1391:conditional,
 C1392:{ITFold1ActualF:mf,ITFold1ActualQ:mq,ITFold1FaceReference:rf,anonymousOnlyChoices:choices},
 C1393:{missingFixedFaceReference:'mean of per-row quire reference contrasts over same-face supported marked rows, if F subset Q',rounding:1e-6,physicalMarkTruthVerified:false,verifiedManuscriptReadings:0}
};
for(const [k,v] of Object.entries(out))console.log(JSON.stringify({[k]:v}));
