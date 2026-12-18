'use strict';
// Fixed anonymous opportunity counts, exact rational clipping of a triangle.
const input=[{"id":"ZL_odd","cells":[[524,11,10],[179,1,5],[62,2,2]]},{"id":"ZL_even","cells":[[312,8,6],[70,0,1],[15,0,0]]},{"id":"IT_odd","cells":[[2568,48,57],[1886,31,34],[1287,22,19]]},{"id":"IT_even","cells":[[2487,31,25],[1706,11,20],[1187,12,14]]},{"id":"RF_odd","cells":[[2415,28,37],[1704,17,21],[1318,16,7]]},{"id":"RF_even","cells":[[3607,33,41],[3088,16,29],[2643,23,21]]}];
const gcd=(x,y)=>{x=x<0n?-x:x;y=y<0n?-y:y;while(y){[x,y]=[y,x%y];}return x;};
const R=(n,d=1)=>{n=BigInt(n);d=BigInt(d);if(!d)throw Error('zero denominator');if(d<0n){n=-n;d=-d;}const a=gcd(n,d);return [n/a,d/a];};
const add=(x,y)=>R(x[0]*y[1]+y[0]*x[1],x[1]*y[1]);
const neg=x=>R(-x[0],x[1]),sub=(x,y)=>add(x,neg(y));
const mul=(x,y)=>R(x[0]*y[0],x[1]*y[1]), div=(x,y)=>R(x[0]*y[1],x[1]*y[0]);
const det=(a,b,c,d)=>sub(mul(a,d),mul(b,c));
const cmp=(x,y)=>Math.sign(Number(sub(x,y)[0]));
const out=x=>x[0].toString()+'/'+x[1].toString();
const zero=R(0),one=R(1);
function analyze(data){
 const d=data.map(x=>x.cells.map(([n,l,r])=>R(r-l,n)));
 const forms=[[one,zero,zero],[zero,one,zero],[neg(one),neg(one),one],...d.map(([a,b,c])=>[sub(a,c),sub(b,c),c])];
 const names=['w1=0','w2=0','w3=0',...data.map(x=>x.id)];
 const score=([a,b,c],x,y)=>add(add(mul(a,x),mul(b,y)),c);
 const v=new Map();
 for(let i=0;i<forms.length;i++)for(let j=i+1;j<forms.length;j++){
   const [a,b,c]=forms[i],[u,w,z]=forms[j];
   const p=det(a,b,u,w);if(p[0]===0n)continue;
   const x=div(det(neg(c),b,neg(z),w),p),y=div(det(a,neg(c),u,neg(z)),p);
   const s=forms.map(f=>score(f,x,y));if(s.some(v=>v[0]<0n))continue;
   v.set(out(x)+';'+out(y),{x,y,bind:names.filter((_,j)=>s[j][0]===0n)});
 }
 let rows=[...v.values()].sort((a,b)=>cmp(a.y,b.y)||cmp(a.x,b.x));
 const threshold=[];
 for(let i=0;i<d.length;i++)for(const h of [0,2]){
   const o=d[i][h],c=d[i][1];
   threshold.push({value:cmp(o,zero)<0?div(neg(o),sub(c,o)):zero,id:data[i].id,gap:h+1});
 }
 threshold.sort((a,b)=>cmp(b.value,a.value));
 const gaps=data.map((x,i)=>{
   const pooled=R(x.cells.reduce((j,[n,l,r])=>j+r-l,0),x.cells.reduce((j,[n])=>j+n,0)),
        equal=div(d[i].reduce(add,zero),R(3));
   return {id:x.id,rates:d[i].map(out),equalGapWeights:out(equal),pooledOpportunityWeights:out(pooled)};
 });
 const baseZ=data.findIndex(x=>x.id==='ZL_even');const changedZ=d[baseZ].slice();
 changedZ[1]=sub(changedZ[1],R(1,data[baseZ].cells[1][0]));
 return {gaps,afterArtificialZLEvenRightWinBecomesNeither:{signs:changedZ.map(r=>Math.sign(Number(r[0]))),allSixStrictExcludedByAffectedCell:changedZ.every(r=>r[0]<=0n)},vertices:rows.map(({x,y,bind})=>({w:[out(x),out(y),out(sub(sub(one,x),y))],bind})),
   minGap2WithFavorableAllocation:out(rows[0].y),gap2GuaranteeThreshold:out(threshold[0].value),
   bindGuarantee:threshold.filter(x=>cmp(x.value,threshold[0].value)===0).map(({id,gap})=>[id,gap]),physicalDirectionEstablished:false};
}
console.log(JSON.stringify(analyze(input)));
