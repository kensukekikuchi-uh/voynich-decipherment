'use strict';
const perm=x=>x.length?x.flatMap((z,i)=>perm(x.slice(0,i).concat(x.slice(i+1))).map(p=>[z,...p])):[[]];
function layers(p){const l=[];for(let i=0;i<p.length;i++)l[i]=1+Math.max(0,...l.slice(0,i).filter((z,j)=>p[j]>p[i]));return Math.max(0,...l);}
function possible(p,k){const tails=Array(k).fill(-1);function f(i){if(i===p.length)return true;const u=new Set();for(let j=0;j<k;j++){if(tails[j]<p[i]&&!u.has(tails[j])){u.add(tails[j]);const t=tails[j];tails[j]=p[i];const ok=f(i+1);tails[j]=t;if(ok)return true;}}return false;}return f(0);}
function removeTo(p,k){let best=0;for(let m=0;m<(1<<p.length);m++){const s=p.filter((_,i)=>m&(1<<i));if(s.length>best&&layers(s)<=k)best=s.length;}return p.length-best;}
const fixtures=[[3,2,1,0],[2,1,0,5,4,3]].map(p=>{const l=layers(p);return {p,minStreams:l,singleChainDeletionLower:Math.max(0,l-2),minEraseForTwo:removeTo(p,2)};});
const trials=perm([0,1,2,3,4,5]);const histogram={};
for(const p of trials){const l=layers(p);if(!possible(p,l)||possible(p,l-1))throw Error('wrong stream optimum');const d=removeTo(p,2);histogram[d]=(histogram[d]||0)+1;}
if(fixtures.some(x=>x.minEraseForTwo!==2)||trials.length!==720)throw Error('bad fixture');
console.log(JSON.stringify({fixtures,smallPermutationsChecked:trials.length,syntheticDeletionHistogramForTwo:histogram,actualOrderedAnchorMatchVerified:false}));
