"use strict";
const run = function run(){
 const N=45, res=[];
 const choose=(n,k)=>n<k?0:k===2?n*(n-1)/2:k===3?n*(n-1)*(n-2)/6:1;
 function panels(m,k){const a=[];let n=N-(k-1)*(m+1);for(let j=0;j<n;j++)a.push(Array.from({length:k},(_,v)=>j+v*(m+1)));return a;}
 function validate(rows){
 const used=new Set();for(const [m,ts] of rows)for(const [j,t] of ts.entries()){
 if(t<0||t>=N||used.has(t)||j&&t-ts[j-1]<=m)throw Error('panel overlap');
 used.add(t);}return used;
 }
 const A=panels(16,3),B=panels(32,2);
 validate(A.map(t=>[16,t]));validate(B.map(t=>[32,t]));
 const overlap=(a,b,m)=>Math.max(0,Math.min(a.at(-1),b.at(-1))-Math.max(a[0]-m,b[0]-m)+1);
 const lo=(a,m)=>Math.min(...a.flatMap((x,I)=>a.slice(I+1).map(y=>overlap(x,y,m))));
 const solo=[{length:16,panelSize:3,max:A.length,allFullRange:[A.length-9,A.length],minCrossPanelOverlap:lo(A,16),legalPanels:choose(N-2*16,3)},
 {length:32,panelSize:2,max:B.length,allFullRange:[B.length-4,B.length],minCrossPanelOverlap:lo(B,32),legalPanels:choose(N-32,2)}];
 for(let x=1;x<=11;x++){
 const rows=[...A.slice(0,x).map(t=>[16,t]),...B.slice(x+1).map(t=>[32,t])];
 validate(rows);const y=rows.length-x, spoiled=Math.min(9,x+Math.min(4,y)), j=Math.min(4,y);
 const F32=new Set(rows.slice(x,x+j).map(r=>r[1][0])), F16=new Set([...F32,...rows.slice(0,spoiled-j).map(r=>r[1][0])]);
 const decorate=(goal, count)=>{for(let t=0;goal.size<count;t++) if(!rows.some(r=>r[1].includes(t))) goal.add(t);};
 decorate(F32,4);for(const t of F32) F16.add(t);decorate(F16,9);
 const witness=rows.filter(([m,ts])=>ts.every(t=>!(m===16?F16:F32).has(t))).length;
 if(witness!==rows.length-spoiled)throw Error('failure construction');
 res.push({m16:x,m32:y,size:rows.length,minFull:witness});
 }
 return {solo,mixedMaxWithAtLeastOneTriple:11,mixed:res,targetsNeverReusedAcrossPanels:true,trainingHeadingsReused:true};
};
console.log(JSON.stringify(run()));
