'use strict';
const data=[["ZL_odd",[[524,11,10],[179,1,5],[62,2,2]]],["ZL_even",[[312,8,6],[70,0,1],[15,0,0]]],["IT_odd",[[2568,48,57],[1886,31,34],[1287,22,19]]],["IT_even",[[2487,31,25],[1706,11,20],[1187,12,14]]],["RF_odd",[[2415,28,37],[1704,17,21],[1318,16,7]]],["RF_even",[[3607,33,41],[3088,16,29],[2643,23,21]]]];
const G=(a,b)=>{if(a<0n)a=-a;while(b)[a,b]=[b,a%b];return a;};
function F(a,b=1){a=BigInt(a);b=BigInt(b);if(b<0n){a=-a;b=-b;}let d=G(a,b);if(!d||!b)throw Error('invalid');return [a/d,b/d];}
const ad=(a,b)=>F(a[0]*b[1]+b[0]*a[1],a[1]*b[1]),su=(a,b)=>F(a[0]*b[1]-b[0]*a[1],a[1]*b[1]);
const mu=(a,b)=>F(a[0]*b[0],a[1]*b[1]),di=(a,b)=>F(a[0]*b[1],a[1]*b[0]);
const c=(a,b)=>su(a,b)[0]<0n?-1:su(a,b)[0]>0n?1:0,S=x=>x[0]+'/'+x[1], dot=(x,w)=>x.map((v,j)=>mu(v,w[j])).reduce(ad,F(0));
const rows=data.map(([k,p])=>({k,d:p.map(([n,l,r])=>F(r-l,n)),s:p.map(([n,l,r])=>F(l+r,n))}));
const odd=rows.find(x=>x.k==='IT_odd').d,even=rows.find(x=>x.k==='IT_even').d,rf=rows.find(x=>x.k==='RF_even');
const zero=F(0),one=F(1), theta=di(su(even[1],even[0]),ad(su(odd[0],odd[1]),su(even[1],even[0])));
const v=odd.map((x,i)=>ad(mu(theta,x),mu(su(one,theta),even[i]))), delta=v[0];
const p1=di(su(even[1],odd[1]),ad(su(odd[0],odd[1]),su(even[1],even[0]))), top=[p1,su(one,p1),zero];
const q1=di(even[1],su(even[1],even[0])), foot=[q1,su(one,q1),zero];
const lam=di(su(rf.s[0],rf.s[1]),su(even[1],even[0])), cb=rf.s.map((x,i)=>ad(x,mu(lam,even[i]))), alpha=cb[0];
const verify=(w,d,q)=>rows.every(x=>c(dot(x.d,w),d)>=0&&c(dot(x.s,w),q)>=0)&&c(dot(even,w),d)===0&&c(dot(rf.s,w),q)===0;
const covTop=su(alpha,mu(lam,delta));
if(c(theta,zero)<=0||c(theta,one)>=0||c(lam,zero)<=0||c(v[1],delta)!==0||c(v[2],delta)>=0||
   c(cb[1],alpha)!==0||c(cb[2],alpha)>=0||!verify(foot,zero,alpha)||!verify(top,delta,covTop)||c(dot(odd,top),delta)!==0)throw Error('certificate mismatch');
const left=even.map((x,i)=>ad(x,mu(F(2),rf.d[i])));
if(left.some(x=>c(x,zero)<=0))throw Error('left veto failed');
console.log(JSON.stringify({frontier:{alpha:S(alpha),lambda:S(lam),maxUniformRight:S(delta),weightsAtZero:foot.map(S),weightsAtMax:top.map(S),coverageAtMax:S(covTop),coverageAt1PerThousand:S(su(alpha,mu(lam,F(1,1000)))),coverageAt2PerThousand:S(su(alpha,mu(lam,F(2,1000)))),rightDualWeightOnITOdd:S(theta),rightSurplusDual:v.map(S),coverageDual:cb.map(S)},allLeftVeto: left.map(S),actualHistoricalDirectionOrReadingVerified:false}));
