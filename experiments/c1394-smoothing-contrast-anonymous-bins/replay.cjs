'use strict';
function numerator([sx,ix],[sy,iy]){return [sx*iy-sy*ix,sx+iy-sy-ix];}
const q=[[6,1],[15,16],[0,1],[12,6],[0,42]],t=[1,-1,1,-1,0];
function bins(counts,w){
 if(w.reduce((a,b)=>a+b,0)!==0)throw Error('unbalanced contrast');
 const z=new Map(); const add=(n,a)=>z.set(n,(z.get(n)||0)+a);
 for(const [j,[f,i]] of counts.entries()){add(f,w[j]);add(i,-w[j]);}
 return [...z.entries()].filter(e=>e[1]!==0).sort((a,b)=>a[0]-b[0]);
}
function direct(a,counts,w){
 const [s,i]=totals(counts),k=26;
 return counts.reduce((z,[f,m],j)=>z+w[j]*Math.log2(((f+a)/(s+k*a))/((m+a)/(i+k*a))),0);
}
const totals=c=>c.reduce(([x,y],[s,i])=>[x+s,y+i],[0,0]);
const curve=(a,b)=>b.reduce((s,[n,u])=>s+u*Math.log2(n+a),0);
const u=bins(q,t),aa=[0.5,1,3,10,11,20,0.001,5000];
for(const a of aa)if(Math.abs(curve(a,u)-direct(a,q,t))>1e-10)throw Error('bad bins');
const signs=[0.5,1,3,10,11,20].map(a=>Math.sign(curve(a,u)));
const pol=[-180,189,-7,-1];
for(const a of [0.5,1,3,10,11,20])if(Math.sign(pol.reduce((z,p,j)=>z+p*a**j,0))!==Math.sign(curve(a,u)))throw Error('bad polynomial');
const sameAlphaCases=[[[1,0],[0,0],[9,23]],[[3,0],[7,3],[0,20]]],w=[1,-1,0];
for(const q of sameAlphaCases)if(Math.abs(direct(1,q,w)-1)>1e-10||JSON.stringify(totals(q))!=='[10,23]')throw Error('not same input summaries');
const out={
 C1394:{singlePairNumerator:['Sx*Iy-Sy*Ix','Sx+Iy-Sy-Ix'],pairMaximumSignReversals:1},
 C1395:{examplePairSignCoefficients:[numerator(q[0],q[1]),numerator(q[2],q[3])],pairSumPolyAscending:pol,alphas:[0.5,1,3,10,11,20],signs,oldStandardAlpha:1},
 C1396:{sameSyntheticTrainingTotals:[10,23],singlePairContrastAt1:[1,1],signsAt10:sameAlphaCases.map(q=>Math.sign(direct(10,q,w)))},
 C1397:{exampleAnonymousBins:u,checkedAlphas:aa.length},
 C1398:{smallAlphaLogCoefficient:u.find(x=>x[0]===0)?.[1]??0,largeAlphaFirstMoment:u.reduce((s,[n,a])=>s+n*a,0),largeAlphaAbsoluteSecondMoment:u.reduce((s,[n,a])=>s+n*n*Math.abs(a),0),guaranteedNegativeWhenAlphaAbove:349.5},
 C1399:{actualHistoricalSmoothingSensitivity:null,actualWordPositionsAccessed:false,knownSemanticReading:false}
};
for(const [k,v] of Object.entries(out))console.log(JSON.stringify({[k]:v}));
