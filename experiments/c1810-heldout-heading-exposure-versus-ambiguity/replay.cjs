'use strict';
const rows=[[1,8,0,20,118,187],[2,44,1,59,156,110],[4,45,4,188,79,58],[8,45,20,277,28,20],[16,45,36,316,1,8],[32,45,41,321,0,4]];
const changes=(old,now)=>{
 const [a, , ,F0,A0,U0]=old,[b, , ,F1,A1,U1]=now,u=U0-U1,f=F1-F0;
 const lo=Math.max(0,f-A0),hi=Math.min(u,f);
 if(f<0||u<0||lo>hi||F0+A0+U0!==325||F1+A1+U1!==325)throw Error('inconsistent known-location nesting');
 return {from:a,to:b,unseenToForced:[lo,hi],unseenToAmbiguous:[u-hi,u-lo],ambiguousToForced:[f-hi,f-lo]};
};
const original={full:4,forced:188},greedy={full:9,forced:262},worse=2;
const last=rows.at(-1),held=45;
console.log(JSON.stringify({oracleStates:rows,adjacent:rows.slice(1).map((x,i)=>changes(rows[i],x)),fourToThirtyTwo:changes(rows[2],last),eachIncompleteHeadingUnseenPositionsAtLast:last[4]===0&&last[5]===held-last[2]?1:null,minUnseenTypesAt16:Math.ceil(rows.at(-2)[5]/(1+Math.floor((held-1)/17))),minUnseenTypesAt32:Math.ceil(last[5]/(1+Math.floor((held-1)/33))),original,greedy,lostForcedPositionsRange:[worse,last[3]-greedy.forced],newForcedPositionsRange:[greedy.forced-original.forced+worse,last[3]-original.forced],fullBagsLost:[0,worse],newlyFullBags:[greedy.full-original.full,greedy.full-original.full+worse],filledByEitherPolicy:[greedy.full,greedy.full+worse],stillIncompleteUnderEitherAtLeast:held-greedy.full-worse,manuscriptReadingVerified:false}));
