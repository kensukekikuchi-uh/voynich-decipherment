"use strict";
const run = function run(){
 const known=[{titles:43,positions:207,ownTitle:0,otherTitle:10,ownPos:0,otherPos:17},{titles:34,positions:204,ownTitle:22,otherTitle:12,ownPos:58,otherPos:17}];
 const out=(n,a,b)=>{const t=[Math.max(0,a+b-n),Math.min(a,b)];return {n,missing:[a,b],bothMissing:t,onlyOwn:[a-t[1],a-t[0]],onlyOther:[b-t[1],b-t[0]],discordant:[a+b-2*t[1],a+b-2*t[0]],differentMarginal:a-b};};
 let by=known.map(x=>[out(x.titles,x.ownTitle,x.otherTitle),out(x.positions,x.ownPos,x.otherPos)]);
 const combine=(a,b)=>{const x={}; for(const k of Object.keys(a)){x[k]=typeof a[k]==='number'?a[k]+b[k]:a[k].map((z,j)=>z+b[k][j]);}return x;};
 return {literalOwnFound:by[0],literalOwnMissing:by[1],pooled:[combine(by[0][0],by[1][0]),combine(by[0][1],by[1][1])],orderOfEntries:['title','character-position'],physicalTruthInManuscriptEstablished:false};
};
const joint = function run(){
 const exact=[];
 for(let x=0;x<=12;x++){
  let current=new Set([0]);
  for(const [status,count] of [[3,x],[1,22-x],[2,12-x],[0,x]])for(let j=0;j<count;j++){
    const opts=[];
    for(let o=0;o<=6;o++)for(let a=0;a<=6;a++)if((o>0)==!!(status&1)&&(a>0)==!!(status&2)){
      for(let y=Math.max(0,o+a-6);y<=Math.min(o,a);y++)opts.push([o,a,y]);
    }
    const nxt=new Set();
    for(const key of current){
      const y0=key%18,a0=(key/18|0)%18,o0=key/(18*18)|0;
      for(const [o,a,y] of opts)if(o+o0<=58&&a+a0<=17&&y+y0<=17)nxt.add((o+o0)*18*18+(a+a0)*18+y+y0);
    }
    current=nxt;
  }
  const ys=[];for(let y=0;y<=17;y++)if(current.has(58*18*18+17*18+y))ys.push(y);
  if(ys.length!==(x?6+x:1))throw Error('shape');exact.push([x,ys[0],ys.at(-1)]);
 }
 return exact;
};
console.log(JSON.stringify({...run(),pairedMissingInLiteralAbsentTitleAndPositions:joint()}));
