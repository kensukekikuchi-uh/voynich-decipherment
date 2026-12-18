'use strict';
const rows=[["ZL_odd",[[524,11,10],[179,1,5],[62,2,2]]],["ZL_even",[[312,8,6],[70,0,1],[15,0,0]]],["IT_odd",[[2568,48,57],[1886,31,34],[1287,22,19]]],["IT_even",[[2487,31,25],[1706,11,20],[1187,12,14]]],["RF_odd",[[2415,28,37],[1704,17,21],[1318,16,7]]],["RF_even",[[3607,33,41],[3088,16,29],[2643,23,21]]]];
const g=(a,b)=>{if(a<0n)a=-a;while(b)[a,b]=[b,a%b];return a;};
function F(a,b=1){a=BigInt(a);b=BigInt(b);if(b<0n){a=-a;b=-b;}const d=g(a,b);if(!d||!b)throw Error('invalid rational');return [a/d,b/d];}
const add=(a,b)=>F(a[0]*b[1]+b[0]*a[1],a[1]*b[1]);
const sub=(a,b)=>F(a[0]*b[1]-b[0]*a[1],a[1]*b[1]);
const mul=(a,b)=>F(a[0]*b[0],a[1]*b[1]);
const div=(a,b)=>F(a[0]*b[1],a[1]*b[0]);
const cmp=(a,b)=>sub(a,b)[0]<0n?-1:sub(a,b)[0]>0n?1:0;
const mix=(v,w)=>v.map((z,i)=>mul(z,w[i])).reduce(add,F(0));
const fmt=a=>a[0]+'/'+a[1];
const all=rows.map(([id,R])=>({id,d:R.map(([n,l,r])=>F(r-l,n)),c:R.map(([n,l,r])=>F(l+r,n)),onHit:R.map(([n,l,r])=>l+r?fmt(F(r-l,r+l)):null)}));
const IT=all.find(x=>x.id==='IT_even'),RF=all.find(x=>x.id==='RF_even');
const unit=i=>[0,1,2].map(j=>F(i===j?1:0));
const w0=unit(0), upper=mix(RF.c,w0);
if(RF.c.slice(1).some(x=>cmp(x,upper)>=0)||all.some(x=>cmp(mix(x.c,w0),upper)<0))throw Error('incorrect unconstrained witness');
const E=j=>{const u=unit(j), x=div(IT.d[j],sub(IT.d[j],IT.d[0]));u[0]=x;u[j]=sub(F(1),x);return u;};
const V=[unit(1),unit(2),E(1),E(2)], c=V.map(w=>mix(RF.c,w)), w=V[2], b=c[2];
if(c.some((x,i)=>i!==2&&cmp(x,b)>=0)||
 !all.every(x=>cmp(mix(x.c,w),b)>=0&&cmp(mix(x.d,w),F(0))>=0&&cmp(x.d[1],F(0))>0))throw Error('wrong right-constrained witness');
if(cmp(mix(IT.d,w),F(0))!==0)throw Error('strict optimum unexpectedly attained');
console.log(JSON.stringify({perCellConditionalDirection:all.map(x=>[x.id,x.onHit]),unconstrained:{weights:w0.map(fmt),worstCoverage:fmt(upper),binding:'RF_even'},rightNonstrict:{weights:w.map(fmt),worstCoverage:fmt(b),coverageByCell:all.map(x=>[x.id,fmt(mix(x.c,w))]),binding:['RF_even_coverage','IT_even_direction']},rightStrictSupremum:fmt(b),actualPhysicalDirectionOrReadingVerified:false}));
