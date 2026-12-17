'use strict'
const raw=name=>require('node:fs').readFileSync(require('node:path').join(__dirname,...name),'utf8')
const hash=s=>require('node:crypto').createHash('sha256').update(s).digest('hex')
const core=(hash=>{
const ser=x=>JSON.stringify(x)+'\n', cmp=(a,b)=>{for(let i=0;i<Math.min(a.length,b.length);i++)if(a[i]!==b[i])return a[i]-b[i];return a.length-b.length}
const assert=b=>{if(!b) throw Error('C228 invariant')}
const uniq=x=>Array.from(new Set(x.map(ser)),JSON.parse).sort(cmp)
const sum=x=>x.reduce((a,b)=>a+b,0), size=p=>sum(p.map((x,i)=>x*(i+1)))
const F=[1n]
function fact(n){assert(n>=0);for(let j=F.length;j<=n;j++)F.push(F[j-1]*BigInt(j));return F[n]}
const bin=(n,k)=>k<0||k>n?0n:fact(n)/fact(k)/fact(n-k)
const choices=p=>p.reduce((s,r,i)=>s/fact(r)/(fact(i+1)**BigInt(r)),fact(size(p)))
const dec=(p,k)=>{let q=p.slice();if(k>0){assert(q[k-1]>0);q[k-1]--;if(k>1)q[k-2]++}return q}
const red=(n,d)=>{assert(n>=0n&&d>0n);let a=n,b=d;while(b)[a,b]=[b,a%b];return [n/a,d/a]}
const plus=([a,b],[c,d])=>red(a*d+b*c,b*d)
const align=(n,mode)=>BigInt(mode?mode*n:1)
function term(m,p,z,mode){
 let d=size(p),r=m.length,v=sum(z),q=r-v,P=choices(p)
 assert(d>=3&&q>=0&&p.length===z.length&&m.every(k=>k>=d-1))
 let e=[1n,...Array(q).fill(0n)],a=P*fact(v),b=1n
 for(let n of m){
  a*=bin(n,d-1)
  for(let i=q;i>0;i--)e[i]+=e[i-1]*BigInt(n-d+1)
 }
 a*=e[q]*align(d,mode)**BigInt(q)
 b*=(BigInt(d)*P)**BigInt(q)
 for(let j=0;j<z.length;j++)if(z[j]){
  let k=j+1,count=BigInt(z[j])
  a*=(align(d-1,mode)*BigInt(k*p[j]))**count
  b*=fact(z[j])*choices(dec(p,k))**count
 }
 return red(a,b)
}
function* dist(t,r,lo=0){
 if(!r){if(!t)yield [];return}
 for(let k=lo;k*r<=t;k++)for(let tail of dist(t-k,r-1,k))yield [k,...tail]
}
function prep(src,old){
 assert(hash(src)==='0a421ab8ce3c6c3e55caa713473b1b15c48512aa9d1a7d1cd1e4ec0d764b335e'&&hash(old)==='b146afc134f8b2e67069feb2276edb7f29e7d4cc89b96bd6465a55fb0375254a')
 let rows=JSON.parse(src),cases=JSON.parse(old)[1]
 assert(rows.length===42&&rows.every(a=>a.length===18))
 let w=uniq(cases.flatMap(([v,n,a,b,c,d,Q])=>Q.map(([r,s,g,h])=>[v,a,b,c,d,r,s,g,h])))
 assert(ser(w)===ser(uniq(rows.map(a=>[...a.slice(0,5),10,26,a[14],a[15]]))))
 let tab=uniq(rows.map(a=>[26-sum(a.slice(5,9)),...a.slice(5,14)]))
 assert(tab.every(a=>size(a.slice(0,5))===30&&sum(a.slice(5))>=9&&sum(a.slice(5))<=10))
 return tab
}
function run(tab){
 let lengths=[]
 for(let extra of dist(9,10)){
  let m=extra.map(n=>29+n)
  lengths.push([m,...[0,1,2].map(mode=>{
   let [a,b]=tab.reduce((s,t)=>plus(s,term(m,t.slice(0,5),t.slice(5),mode)),[0n,1n])
   return a>b?['1','1']:[String(a),String(b)]
  })])
 }
 assert(lengths.length===30&&lengths.every((z,i)=>sum(z[0])===299&&(!i||cmp(lengths[i-1][0],z[0])<0)))
 let summary=[1,2,3].map(c=>{
  let x=0n,y=1n,ii=[]
  lengths.forEach((t,i)=>{
   let [a,b]=t[c].map(BigInt)
   if(a*y>x*b){x=a;y=b;ii=[]}
   if(a*y===x*b)ii.push(i)
  })
  return [String(x),String(y),ii,String(y/(200n*x))]
 })
 return ser([tab,lengths,summary])
}
function* allPartitions(d,s=[],n=0){
 if(!d){yield s;return}
 for(let k=0;k<=n;k++)yield* allPartitions(d-1,s.concat(k),Math.max(n,k+1))
}
const norm=a=>{let seen=new Map();return a.map(x=>{if(!seen.has(x))seen.set(x,seen.size);return seen.get(x)}).join(':')}
const profile=(a,n)=>{let c=new Map();for(let x of a)c.set(x,(c.get(x)||0)+1);let z=Array(n).fill(0);for(let k of c.values())z[k-1]++;return z}
function* perms(a){if(!a.length){yield [];return}for(let i=0;i<a.length;i++)for(let b of perms(a.slice(0,i).concat(a.slice(i+1))))yield [a[i],...b]}
function* alignments(x,mode){
 for(let base of (mode===2?[x,x.slice().reverse()]:[x]))for(let i=0;i<(mode?x.length:1);i++)yield base.slice(i).concat(base.slice(0,i))
}
function tests(){
 let nshape=0,nassign=0,nperm=0,nmatch=0,nupper=0
 for(let d=3;d<=5;d++){
  let census=new Map()
  for(let a of allPartitions(d)){
   let key=ser(profile(a,d))
   if(!census.has(key))census.set(key,[])
   census.get(key).push(a)
  }
  for(let [key,arr]of census){
   let p=JSON.parse(key);assert(choices(p)===BigInt(arr.length));nshape++
   for(let a of arr)for(let g=-1;g<d;g++){
    let t=a.filter((v,i)=>i!==g),n=t.length,goal=norm(t)
    let k=g<0?0:a.filter(q=>q===a[g]).length
    assert(ser(profile(t,d))===ser(dec(p,k)))
    let L=Number(choices(dec(p,k)))
    for(let b of [t,t.concat(d),t.concat(t[0])]){
     let stats=new Map()
     for(let y of perms(b)){
      nperm++
      let retained=y.slice(0,n)
      for(let mode=0;mode<3;mode++)for(let order of alignments(retained,mode)){
       let pk=ser([mode,profile(order,d)])
       if(!stats.has(pk))stats.set(pk,[0,0])
       let u=stats.get(pk);u[0]++;if(norm(order)===goal){u[1]++;nmatch++}
      }
     }
     for(let [pk,[count,good]]of stats){
      let [mode,inventory]=JSON.parse(pk)
      assert((cmp(inventory,dec(p,k))===0?count:0)===good*L)
     }
    }
   }
  }
  for(let [key,arr]of census){
   let p=JSON.parse(key),R=3
   for(let m of [[d-1,d,d],[d-1,d-1,d+1]])for(let mode=0;mode<3;mode++){
    let cnt=new Map()
    for(let a of arr){
     let cols=new Map()
     for(let v of a)cols.set(v,(cols.get(v)||0)+1)
     let q=[]
     for(let u of m){
      let ways=Array(d+1).fill(0)
      for(let mask=0;mask<(1<<u);mask++){
       let keep=Array.from({length:u},(_,j)=>j).filter(j=>mask>>j&1)
       for(let g=-1;g<d;g++)if(keep.length===d-(g>=0?1:0)){
        let k=g<0?0:cols.get(a[g])
        for(let y of alignments(keep,mode))ways[k]++
       }
      }
      q.push(ways)
     }
     for(let i=0;i<=d;i++)for(let j=0;j<=d;j++)for(let k=0;k<=d;k++){
      let a=q[0][i]*q[1][j]*q[2][k]
      if(!a)continue
      let z=Array(d).fill(0)
      for(let b of [i,j,k])if(b)z[b-1]++
      let key=ser(z)
      cnt.set(key,(cnt.get(key)||0n)+BigInt(a));nassign++
     }
    }
    for(let [key,weight]of cnt){
     let z=JSON.parse(key),den=BigInt(arr.length)**BigInt(R-sum(z))
     for(let i=0;i<d;i++)if(z[i])den*=choices(dec(p,i+1))**BigInt(z[i])
     let [x,y]=term(m,p,z,mode)
     assert(x*den===y*weight);nupper++
    }
   }
  }
 }
 return [nshape,nassign,nperm,nmatch,nupper]
}
return {tests,prep,run,choices,term}
})(hash)
const check=x=>{if(!x)throw Error('C228 mismatch')}
const mode=process.argv[2]
check(['--toys','--full'].includes(mode))
check(JSON.stringify(core.tests())==='[15,5832,157440,314876,489]')
if(mode==='--full'){
 const first=raw(['..','c225-repetitions','expected.jsonl'])
 const second=raw(['..','c222-separation','expected.jsonl'])
 const input=core.prep(first,second)
 check(hash(JSON.stringify(input)+'\n')==='387e3f3b86cb7ed8299d4b2eac9a3bf3db5b3389a39ee9f1cbccb111982dde5c')
 const out=core.run(input)
 check(hash(out)==='581292ed992e3ab0b46ec77d8518cc4a1a45d4cc162407b0aa87f01c55216add'&&raw(['expected.jsonl'])===out)
}
console.log('C228: checks passed',mode)
