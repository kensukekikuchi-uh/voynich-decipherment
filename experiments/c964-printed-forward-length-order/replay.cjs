'use strict';

const analyze = function(){
  const f=[1];for(let i=1;i<=10;i++)f[i]=f[i-1]*i;
  const families=[];
  function parts(n,cap,a){
    if(n===0){if(a.reduce((x,y)=>x*f[y],1)===72)families.push(a);return;}
    for(let k=Math.min(n,cap);k>=1;k--)parts(n-k,k,[...a,k]);
  }
  parts(10,10,[]);
  if(families.length!==1)throw Error('multiplicity');
  const counts=families[0].slice(), seq=[];
  const hist={},both={},cycHist={};
  const dp=new Uint8Array(11);
  function lcsAt(a,b,r){
    dp.fill(0);
    for(let i=0;i<10;i++){
      let diag=0;
      for(let j=1;j<=10;j++){
        const old=dp[j];
        dp[j]=a[i]===b[(j-1+r)%10]?diag+1:Math.max(dp[j-1],old);diag=old;
      }
    }
    return dp[10];
  }
  function add(o,k){o[k]=(o[k]||0)+1;}
  let count=0,maxGain=0;
  function go(){
    if(seq.length===10){
      const s=seq.slice().reverse(),fixed=lcsAt(seq,s,0);
      let best=fixed;
      for(let r=1;r<10;r++)best=Math.max(best,lcsAt(seq,s,r));
      count++;add(hist,fixed);add(cycHist,best);add(both,`${fixed},${best}`);
      maxGain=Math.max(maxGain,best-fixed);return;
    }
    for(let t=0;t<counts.length;t++)if(counts[t]>0){
      counts[t]--;seq.push(t);go();seq.pop();counts[t]++;
    }
  }
  go();
  const ordered=Map=>Object.fromEntries(Object.entries(Map).sort((x,y)=>x[0].localeCompare(y[0])));
  function omissions(hist){
    const k=Object.keys(hist).map(Number);
    return [10-Math.max(...k),10-Math.min(...k)];
  }
  const odd=families[0].filter(x=>x%2===1).length;
  if(count!==50400||odd!==4||omissions(hist).join(',')!=='3,7'||omissions(cycHist).join(',')!=='2,5')throw Error('bounds');
  return {
    C964:{n:10,archivedBijectionsPreservingLengths:72,anonymousMultiplicityPatterns:families,
      referenceLengthSequenceIsReverseOfSourceUnderArchivedAlignment:true},
    C965:{oddClasses:odd,minimumPairedOmissionsInOriginalDirection:3,fixedForwardOmissionEnvelope:omissions(hist)},
    C966:{circleAllowingRelativeRotationButNotDirectionReversal: true, maxFixedPositionsOfReflection:2,
      exactLengthMatchAllowedByForwardRotations:false,circularForwardOmissionEnvelope:omissions(cycHist)},
    C967:{enumeratedArtificialSequences:count,fixedDirectionLCS:hist,rotationBestLCS:cycHist,
      jointLCS:ordered(both),maximumGainByRotation: maxGain},
    C968:{archivedActualOrderOfLengthClassesRecovered:false,pairsOmittedAreWholeWordsNotCharacterChanges:true,
      noObservedManuscriptReadingDirection:true,independentlyVerifiedManuscriptReadings:0,originalDataRead:false}
  };
};
process.stdout.write(JSON.stringify(analyze()) + '\n');
