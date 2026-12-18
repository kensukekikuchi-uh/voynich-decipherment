'use strict';

const analyze = function () {
  const letters="HRUV", pairs=["HR","HU","HV","RU","RV","UV"];
  const pairn=k=>k*(k-1)/2;
  const bit=word=>1<<pairs.indexOf(word);
  const settings=[
    {panel:"r1",arms:[["HU","HV","UV"],...Array.from({length:24},()=>["HUV"])],d:10,ms:0,mp:0},
    {panel:"r2",arms:Array.from({length:18},()=>["HRUV"]),d:30,ms:0,mp:0},
    {panel:"r3",arms:[["HV"],...Array.from({length:6},()=>["HUV"])],d:9,ms:2,mp:4}
  ];
  const G=bit("HV")|bit("UV");
  function partitions(k){
    const q=[];
    function go(a,m){
      if(a.length===k){q.push(a);return;}
      for(let j=0;j<=m+1;j++)go([...a,j],Math.max(m,j));
    }
    go([0],0);return q;
  }
  const described={};
  for(const a of ["HU","HV","UV","HUV","HRUV"]){
    described[a]=[];
    for(const p of partitions(a.length)){
      const labels=[...new Set(p)];
      const freq=labels.map(x=>p.filter(y=>y===x).length);
      let mask=0,d=0;
      for(let i=0;i<a.length;i++)for(let j=i+1;j<a.length;j++)if(p[i]!==p[j]){
        mask|=bit(a[i]+a[j]);d++;
      }
      for(let m=0;m<=freq.filter(x=>x===1).length;m++)
        described[a].push({a,p,freq,mask,d,ms:Number(m>0),mp:pairn(a.length)-pairn(a.length-m)});
    }
  }
  let panelMasks=[];
  for(const {arms,d,ms,mp} of settings){
    let state=new Set(["0/0/0/0"]);
    for(const ao of arms){
      const next=new Set();
      for(const s of state){const [d0,m0,p0,mask]=s.split('/').map(Number);
        for(const a of ao)for(const x of described[a]){
          if(d0+x.d>d||m0+x.ms>ms||p0+x.mp>mp)continue;
          next.add([d0+x.d,m0+x.ms,p0+x.mp,mask|x.mask].join('/'));
        }
      }
      state=next;
    }
    panelMasks.push([...new Set([...state].map(x=>x.split('/').map(Number)).filter(([a,b,c])=>a===d&&b===ms&&c===mp).map(x=>x[3]))].sort((a,b)=>a-b));
  }
  const all=panelMasks.reduce((old,ms)=>[...new Set(old.flatMap(x=>ms.map(m=>x|m)))],[0]).sort((a,b)=>a-b);
  const add=[...new Set(all.map(m=>m|G))].sort((a,b)=>a-b);
  function cover(ok){
    const defect=pairs.reduce((mask,p,i)=>mask|((!ok.has(p[0])&&!ok.has(p[1]))?1<<i:0),0);
    return x=>(x&defect)===0;
  }
  const variants=Array.from({length:16},(_,mask)=>new Set([...letters].filter((_,i)=>mask>>i&1))).sort((a,b)=>a.size-b.size||[...a].join('').localeCompare([...b].join('')));
  const minimum=(m)=>variants.find(v=>cover(v)(m)).size;
  function report(masks){
    const can=variants.filter(v=>masks.some(cover(v)));
    const allCan=variants.filter(v=>masks.every(cover(v)));
    return {maskCount:masks.length,minCoverCanBe:[...new Set(masks.map(minimum))].sort(),
      distinctMasksByMinCover:Object.fromEntries([1,2,3].map(k=>[k,masks.filter(m=>minimum(m)===k).length])),
      sizeOneMayCover:can.filter(s=>s.size===1).map(s=>[...s].join('')),
      sizeTwoMayCover:can.filter(s=>s.size===2).map(s=>[...s].join('')),
      sizeTwoCoversEveryCompletion:allCan.filter(s=>s.size===2).map(s=>[...s].join('')),
      pairDisagreementsForced:pairs.filter((_,i)=>masks.every(m=>m>>i&1))};
  }
  function minimaFor(allowed){
    const results=[];
    for(const {arms,d,ms,mp} of settings){
      let state=new Set(["0/0/0/0"]);
      for(const ao of arms){
        const next=new Set();
        for(const s of state){const [d0,m0,p0,c]=s.split('/').map(Number);
          for(const a of ao)for(const x of described[a]){
            if(d0+x.d>d||m0+x.ms>ms||p0+x.mp>mp)continue;
            const kept=new Set(x.p.filter((_,i)=>!allowed.has(x.a[i])));
            if(kept.size>1) continue;
            const best=kept.size===0?Math.max(...x.freq):x.p.filter(i=>kept.has(i)).length;
            next.add([d0+x.d,m0+x.ms,p0+x.mp,c+(x.a.length-best)].join('/'));
          }
        }
        state=next;
      }
      const costs=[...new Set([...state].map(x=>x.split('/').map(Number)).filter(([a,b,c])=>a===d&&b===ms&&c===mp).map(x=>x[3]))];
      if(!costs.length)return null;results.push([Math.min(...costs),Math.max(...costs)]);
    }
    return results.reduce(([a,b],[x,y])=>[a+x,b+y],[0,0]);
  }
  const two=variants.filter(x=>x.size===2);
  const baseCosts=Object.fromEntries(two.map(s=>[[...s].join(''),minimaFor(s)]));
  const groupedCosts=Object.fromEntries(two.map(s=>{
    const key=[...s].join(''),old=baseCosts[key];
    if(!old||!cover(s)(G))return [key,null];
    const extra=s.has("V")?1:2;
    return [key,old.map(x=>x+extra)];
  }));
  const reply={C975:{edgeOrder:pairs,panelMaskCounts:panelMasks.map(x=>x.length),individualStarOnly:report(all)},
    C976:{addingTargetEdges:["HV","UV"],combined:report(add),
      transitionsRequiringMoreEditableVersions:all.filter(m=>minimum(m|G)>minimum(m)).map(m=>({
        originalEdges:pairs.filter((_,i)=>m>>i&1),from:minimum(m),to:minimum(m|G)
      })), masksNotProbabilityDistribution:true},
    C977:{wholeRecordCostsForTwoAllowedEditableVersions:baseCosts,
      costsIncludingSeparateGroupPosition:groupedCosts},
    C978:{isVertexCoverExactlyWhenTwoUneditableVersionsNeverDisagree:true,
      allowingAnyThreeCodesAlwaysCanImposeAgreementWithoutRequiringUnchangedAnchorAtEverySite:true,
      namedOneEditorContextsArePriorResults:true,
      graphCountsNotFrequencies:true,actualTruthNotSpecified:true,originalDataRead:false,independentlyVerifiedManuscriptReadings:0}};
  return reply;
};
process.stdout.write(JSON.stringify(analyze()) + '\n');
