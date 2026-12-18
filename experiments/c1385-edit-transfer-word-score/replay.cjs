'use strict';
function classify(es){
 const mode=rows=>{const m=new Map();for(const [x,y] of rows)m.set(x,(m.get(x)||[]).concat(y));return x=>m.get(x)?.length===1?m.get(x)[0]:x;};
 const f=mode(es),g=mode(es.map(([x,y])=>[y,x])),edges=es.filter(([x,y])=>f(x)===y&&g(y)===x),p=new Map(edges);
 const cyc=edges.filter(([x,y])=>{let z=y;for(let t=0;t<edges.length;t++){if(z===x)return true;if(!p.has(z))return false;z=p.get(z);}return false;});
 return {f,g,cycleCount:cyc.length,cf:mode(cyc),cg:mode(cyc.map(([x,y])=>[y,x]))};
}
const graph=[[0,1],[1,0],[2,3],[4,5],[6,5],[6,7],[8,9]], six=[0,1,2,3,4,5];
const fixtures=[
 ['lowerWords',graph,[0,2,4,6,8,10],2,[[0,1],[1,1]],4,7],
 ['upperWords',graph,[10,11,12,13,14,15],2,[[39,3],[39,4]],4,7],
 ['fiveCycleEdges',[[0,1],[1,2],[2,3],[3,4],[4,0],[5,7],[6,7]],six,59,null,5,12],
 ['threeReverseTies',[[0,1],[2,3],[4,3],[5,6],[7,6],[8,9],[10,9]],six,0,null,2,1]
];
const lens=[...Array(13).fill(7),...Array(26).fill(6),...Array(9).fill(7),...Array(3).fill(6)];
function run([name,edges,correct,b,damagedAt,h,v]){
 const ms=classify(edges),diffs=[];let rem=0;
 for(let i=0;i<17;i++){
  if(correct.includes(i))diffs.push([0,1]);
  else {rem++;diffs.push(rem<=4?[h,edges.find(([x])=>x===h)[1]]:rem<=6?[h,12]:[13,12]);}
 }
 let g=0,hh=0,vv=0,bb=0,old=[0,0,0,0],cycle=[0,0],words=[0,0],base=[0,0];
 for(const [w,n] of lens.entries()){
  let okh=true,okv=true,orig=true;
  for(let k=0;k<n;k++){
   let x=14,y=14;const interior=k>0&&k<n-1;
   if(w>=39&&(k===1||(w<44&&k===2)))[x,y]=diffs[g++];
   else if(interior){
    const reserve=damagedAt?.some(([i,j])=>i===w&&j===k)||(!damagedAt&&bb<b);
    if(reserve){x=y=0;bb++;}
    else if(hh<138-b){x=y=h;hh++;}
    else if(vv<59-b){x=y=v;vv++;}
   }
   const ph=interior?ms.f(x):x,pv=interior?ms.g(y):y,ch=interior?ms.cf(x):x,cv=interior?ms.cg(y):y;
   if(x===y){old[1]+=ph!==y;old[3]+=pv!==x;}else{old[0]+=ph===y;old[2]+=pv===x;base[0]++;orig=false;}
   cycle[0]+=ch!==y;cycle[1]+=cv!==x;
   okh&&=ch===y;okv&&=cv===x;
  }
  words[0]+=okh;words[1]+=okv;base[1]+=orig;
 }
 if(JSON.stringify(old)!=='[10,138,6,59]'||JSON.stringify(base)!=='[17,39]'||g!==17||bb!==b)throw Error(name+': '+JSON.stringify([old,base,g,bb]));
 return {cycleEdges:ms.cycleCount,revisedCharacterErrors:cycle,revisedExactWords:words};
}
const z=Object.fromEntries(fixtures.map(s=>[s[0],run(s)]));
const out={
 C1385:{originalMismatches:17,originalDifferentWords:12,originalExactWords:39,bounds:'max(0,39+max(0,r-5)-b) <= exact <= 39+r'},
 C1386:{sameCharacterErrors:z.lowerWords.revisedCharacterErrors,possibleExactWordsExamples:[z.lowerWords.revisedExactWords,z.upperWords.revisedExactWords]},
 C1387:{reverseTieKeysAtLeast:1,maxCycleEdges:5,ifReverseTieKeysThreeCharacterErrors:z.threeReverseTies.revisedCharacterErrors,ifCycleEdgesFiveCharacterErrors:z.fiveCycleEdges.revisedCharacterErrors},
 C1388:{strictWordGainGuaranteedByLowerBoundExactlyAt:{r:6,b:0},actualRevisedExactWordCount:null,verifiedManuscriptReadings:0}
};
for(const [k,v] of Object.entries(out))console.log(JSON.stringify({[k]:v}));
