'use strict';
function data(rect){
 const rows=[];
 const add=(q,h,l,c,n,z,it=z)=>rows.push({q,h,l,c,n,z,it});
 add('M',1,'A','B',1,20,40);add('M',1,'A','T',1,20);
 add('N',1,'A','C',2,40);add('N',1,'A','T',1,20);
 add('O',0,'A','H',3,20,40);add('O',0,'A','P',1,20);
 add('A',1,'A','H',1,40);add('A',1,'A','T',1,20);
 add('H',1,'A','H',1,40);add('H',1,'A','T',1,20);
 add('K',0,'A','P',15,20);add('D',0,'A','H',2,20);
 add(rect?'K':'U',2,'B','H',1,20);add(rect?'D':'V',2,'B','H',1,20);
 add('B',3,'B','B',18,20);add('E',1,'A','T',2,20);add('F',1,'A','H',118,20);
 for(const [i,q]of [...'GIJLQRSWX'].entries())add(q,1,'A','S',i?1:16,20);
 return rows;
}
const cell=r=>[r.q,r.h,r.l].join(':');
function staticDesign(rows,len){
 const counts={};for(const o of rows)counts[o.c]=(counts[o.c]??0)+o.n;
 const by={};for(const o of rows)(by[cell(o)]??=[]).push(o.c);
 const mixed=Object.entries(by).filter(([,c])=>c.length===2).map(([k,c])=>[k.split(':')[0],c.slice().sort().join('')]).sort();
 const face=rows.flatMap(o=>Array.from({length:o.n},()=>o)),pre=[],post=[];
 for(let i=0;i<face.length;i++)for(let j=i+1;j<face.length;j++){
 const u=face[i],v=face[j];
 if(u.c===v.c||cell(u)!==cell(v)||Math.max(u[len],v[len])*4>Math.min(u[len],v[len])*5)continue;
 pre.push([i,j]);
 if([u.c,v.c].every(c=>face.filter(z=>z.c===c&&z.q!==u.q&&z.h===u.h&&z.l===u.l).length>=2))post.push([i,j]);
 }
 return {faces:face.length,counts:Object.fromEntries(Object.entries(counts).sort()),mixed,cells:Object.keys(by).length,occupied:rows.length,pre:pre.length,post:post.length,postFaces:new Set(post.flat()).size,postQuires:new Set(post.map(([i])=>face[i].q)).size};
}
function gcd(a,b){if(b===0n)return a<0n?-a:a;return gcd(b,a%b)}
function rank(A){
 const R=A.map(z=>z.map(BigInt));let p=0,w=R[0].length;
 for(let k=0;k<w&&p<R.length;k++){
  const j=R.findIndex((r,i)=>i>=p&&r[k]!==0n);if(j<0)continue;
  [R[p],R[j]]=[R[j],R[p]];
  for(let i=p+1;i<R.length;i++)if(R[i][k]){
   const a=R[p][k],b=R[i][k], v=R[i].map((e,j)=>a*e-b*R[p][j]);
   const d=v.reduce((u,k)=>gcd(u,k),0n);R[i]=d?v.map(x=>x/d):v;
  }
  p++;
 }
 return p;
}
function check(rows,main){
 const R=rows.filter(r=>r.q!=='O'),cols=r=>['c'+r.c,...(main?['q'+r.q,'h'+r.h,'l'+r.l]:['cell'+cell(r)])];
 const tags=[...new Set(R.flatMap(cols))];
 const X=R.map(r=>tags.map(t=>Number(cols(r).includes(t))));
 const contrast=tags.map(t=>Number(t==='cP')-Number(t==='cH'));
 const a=rank(X),b=rank(X.concat([contrast]));
 return {rank:a,rankWithContrast:b,HPIdentified:a===b};
}
const results=[false,true].map(rect=>{
 const R=data(rect);
 return {fourGroupBridge:rect,ZL:staticDesign(R,'z'),ITAndRF:staticDesign(R,'it'),separableNuisance:check(R,true),freeCellNuisance:check(R,false)};
});
for(const o of results)if(o.ZL.faces!==194||o.ZL.cells!==21||o.ZL.occupied!==26||o.ZL.pre!==4||o.ZL.post!==3||o.ZL.postFaces!==4||o.ZL.postQuires!==1||o.ITAndRF.pre!==0||o.freeCellNuisance.HPIdentified||o.separableNuisance.HPIdentified!==o.fourGroupBridge)throw Error('synthetic margins');
const output={
 C1119:{oldTrainingHasSameHandCurrierForTargetClassPair:true,wholeHeldQuireRemoved:true,freeCellModelOldHPNotIdentified:true},
 C1120:{structuralAlternative:'add class + separate quire + separate hand + separate Currier effects',sufficientBridge:'P@q1 and H@q2 at one shared hand/Currier plus one class X at the two quires in another shared hand/Currier',arithmeticContrast:'P_q1 minus H_q2 minus (X_q1 minus X_q2)'},
 C1121:{twoArtificialSupportCompletions:results,artificialFieldsAreNotActualIncidence:true},
 C1122:{needOnlyAnonymousOccupiedIncidenceRowsAndFixedTrainingRule:true,rankCriterion:'adding the contrast as a row; identifiable iff rank unchanged',actualRankForNewNuisanceModelKnown:false},
 C1123:{separateMainEffectsRequireAdditionalNoInteractionAssumption:true,zeroFittedClassifierOrManuscriptReadings:true,originalDataRead:false}
};
process.stdout.write(JSON.stringify(output)+'\n');
