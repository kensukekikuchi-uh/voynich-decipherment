'use strict';

const analyze = function(){
  const partitions=[[4],[3,1],[2,2],[2,1,1],[1,1,1,1]];
  function summarize(p){
    let lo=0;
    const longGroups=p.map(n=>Array.from({length:n},()=>lo++));
    const bits=(t,c)=>1<<(3*t+c);
    function local(withC){
      const options=[];
      for(const g of longGroups)for(const h of g)for(const v of g)for(const c of (withC?g:[-1])){
        options.push([bits(h,0)|bits(v,1)|(c<0?0:bits(c,2)),Number(h!==v),Number(h!==v||(c>=0&&c!==h))]);
      }
      return options;
    }
    let dp=new Map([[0,[0,0,0,0]]]);
    function merge(dst,src){
      if(!dst)return src.slice();
      return src.map((x,i)=>i%2?Math.max(x,dst[i]):Math.min(x,dst[i]));
    }
    for(let i=0;i<8;i++){
      const n=new Map(),choices=local(i<6);
      for(const [mask,r] of dp)for(const [m,h,v] of choices){
        const key=mask|m,v2=[r[0]+h,r[1]+h,r[2]+v,r[3]+v];
        n.set(key,merge(n.get(key),v2));
      }
      dp=n;
    }
    const result={};
    for(const [m,v] of dp){
      const groups=Array.from({length:4},(_,t)=>(m>>(3*t))&7);
      if(groups.filter(x=>x===7).length!==3)continue;
      const exception={3:"C",5:"V",6:"H"}[groups.find(x=>x!==7)];
      if(exception)result[exception]=merge(result[exception],v);
    }
    return {formPairTypeCountsPerLongForm:p,lowerBoundLongestFWordLength:Math.max(3,3*p[0]-1),countsByMissingCodeOfTwoCodeType:result};
  }
  const rows=partitions.map(summarize);
  if(rows[4].countsByMissingCodeOfTwoCodeType.H||rows[4].countsByMissingCodeOfTwoCodeType.V)throw Error('four forms');
  return {
    C999:{totalFits:22,anchors:8,distinctShortLongFormPairs:4,characterCompletedInExactDoubleRuns:1,
      formPairSupportCodeCounts:[3,3,3,2],allHaveFitsByHAndV:8,fitByC:6},
    C1000:{deletingSameCharacterAtTwoPositionsYieldsSameShortFormIffPositionsInSameRun:true,
      minLengthForTDistinctExactDoubleRuns:"3*t - 1",actualLongLengthsRecovered:false},
    C1001:{ifFourDistinctLongFormsAllShortFormsAgreeWithinAnchors:true,
      ifFourDistinctLongFormsTwoCodeTypeSupportedByHAndV:true,
      ifFourDistinctLongFormsTwoCodeTypeAppearsOnlyAtOneOrBothCCleanAnchors:true,
      ifTwoCodeTypeLacksHOrVAtLeastOneSameAnchorHVDistinctRun:true},
    C1002:{disagreementCountOrder:["min H/V", "max H/V", "min any", "max any"],groupedAnonymousProfiles:rows},
    C1003:{shortFormAgreementDoesNotIdentifyAnOffsetWithinTheDoubleRun:true,
      actualTypeLabelsOrLocationsObserved:false,manuscriptReadingEstablished:false,originalDataRead:false}
  };
};
const crossCheck = function(){
  const compare=(x,y)=>x.reduce((n,v,i)=>n+Number(v!==y[i]),0);
  function removed(w,i){return w.slice(0,i).concat(w.slice(i+1));}
  let all=0,sameRun=0,different=0,distanceTwo=0;
  function verify(w){
    function ends(i){let a=i,b=i;while(a>0&&w[a-1]===0)a--;while(b+1<w.length&&w[b+1]===0)b++;return [a,b];}
    for(let i=0;i<w.length;i++)for(let j=i+1;j<w.length;j++)if(w[i]===0&&w[j]===0){
      const [as,ae]=ends(i),[bs,be]=ends(j);
      if(ae-as!==1||be-bs!==1)continue;
      const count=compare(removed(w,i),removed(w,j));
      let changes=0;for(let p=i;p<j;p++)changes+=Number(w[p]!==w[p+1]);
      if(changes!==count)throw Error('transition identity');
      all++;
      if(as===bs){sameRun++;if(count!==0)throw Error('same run');}
      else{
        different++;
        if(count<2)throw Error('different run necessary distance');
        if(count===2){
          const gap=w.slice(ae+1,bs);
          if(gap.length===0||gap[0]===0||gap.some(x=>x!==gap[0]))throw Error('two transitions shape');
          distanceTwo++;
        }
      }
    }
  }
  const p=[];
  function build(length){
    if(p.length===length){verify(p);return;}
    for(let x=0;x<3;x++){p.push(x);build(length);p.pop();}
  }
  for(let n=2;n<=8;n++)build(n);
  return {
    C1004:{C366EqualLengthTrainingPairs:111,identical:105,differingPairs:6,differingLetterPositions:7,
      wholePairHammingHistogram:{0:105,1:5,2:1},oldAndNewKeysKnownToCoincide:false},
    C1005:{twoDeletionHammingDistance:"number of adjacent letter changes between the deleted positions",
      differentExactDoubleRunsRequireAtLeastTwoChanges:true,
      withTwoChangesTheAdjacentDoubleRunsHaveOneHomogeneousNonXSeparatorRun:true,
      artificialCaseCounts:{all,sameRun,different,distanceTwo}},
    C1006:{upperBoundDifferentRunAmongActuallyJoinedAnchors:1,
      ifKAnchorsJoinMinimumSameShortForm:"max(0,k-1)",
      allEightJoinWouldForceAtLeastSevenSameShortForms:true,
      ifAllJoinAndTwoCodeTypeLacksHOrVThenExactlyOneDifferentRun:true},
    C1007:{requestedMinimalAdditionalAnonymousField:"whether the unique Hamming-two C366 key joins the old fitting cohort with the same normalized centers",
      actualJoinOrPositionsVerified:false,physicalErrorsOrReadingsEstablished:false,originalDataRead:false}
  };
};
process.stdout.write(JSON.stringify({...analyze(),...crossCheck()}) + '\n');
