'use strict'
// Node, built-ins only. Offline. All comparisons are exact.
const {join}=require('node:path'),{readFileSync:read}=require('node:fs')
const hash=x=>require('node:crypto').createHash('sha256').update(x).digest('hex')
const calc=(hash=>{
'use strict'
const check=x=>{if(!x)throw Error('burst audit failure')}
const fp=['ccba0d9fdfb116c1aa789e01a77ff3cd72a9f88c1b6e655572a010d6af000fea','b354ab11461cd1b1d8f850b528f3f1045795aa7ee61eb84eb9b8ef63ab34a385']
function pre(a,b){
  const [A,B]=[a,b].map((s,i)=>{check(hash(s)===fp[i]);return s.trimEnd().split('\n').map(x=>JSON.parse(x))})
  check(A.length===8&&B.length===3&&hash(JSON.stringify(A[0])+'\n')===B[0][0])
  const out=[]
  for(const v of ['ZL','IT','RF']){
    const [R,N]=A[0][v+'W']
    const [n,l]=A[5][v+'WNF']
    check(n===N&&A[3][v+'WNF'][12]===l&&A[4][v+'WNF'][12]===l)
    out.push([v,'F',N,R,l])
    for(const f of ['D','S']){
      const code=v+f,[d,r]=B[0][1][code],[m,z]=B[1][1][code]
      check(d===N&&r===R&&m===N)
      check(JSON.stringify(B[1][1][code])===JSON.stringify(B[2][1][code]))
      out.push([v,f,N,R,z])
    }
  }
  return out
}
const gcd=(p,q)=>q===0n?p:gcd(q,p%q)
function frac(n,d){
  n=BigInt(n);d=BigInt(d);check(n>=0n&&d>0n);const k=gcd(n,d)
  return [n/k,d/k]
}
const mul=([n,d],[a,b])=>frac(n*a,d*b)
const add=([n,d],[a,b])=>frac(n*b+d*a,b*d)
const odds=k=>[2**Math.max(0,k),2**Math.max(0,-k)]
const ks=[-4,-3,-2,-1,0,1,2]
// U_k <= 1/z iff 7 z (1+theta p)^n <= (1+theta)^l.
// p=b/10000 and 0<=l<=n. Cancel q^l for theta=a/q.
function threshold(n,l,b,k,z,theta=odds(k)) {
  check(0<=l&&l<=n&&0<=b&&b<=10000&&z>=1n)
  if(z===1n)return true
  const [a,q]=theta,top=BigInt(10000*q+b*a),base=BigInt(10000*q)
  const u=7n*z*top**BigInt(n)
  const v=BigInt(10000*(a+q))**BigInt(l)*base**BigInt(n-l)
  return u<=v
}
// Float used to suggest the location only. Certify both neighboring
// values with integer powers. No decisions from logarithms.
function last(high,estimate,test){
  let i=-1,j=high+1
  while(j>i+1){const m=Math.floor((i+j)/2);if(estimate(m))i=m;else j=m}
  while(i>=0&&!test(i))i--
  while(i<high&&test(i+1))i++
  check((i<0||test(i))&&(i===high||!test(i+1)))
  return i
}
function stats(n,l,k) {
  const log=(b,e=0)=>Math.max(0,l-2*e)*Math.log1p(2**k)-(n+e)*Math.log1p(2**k*b/10000)-Math.log(7)
  const cutoff=Math.log(200)
  const memo=new Map()
  const exact=(b,e,z)=>{const key=[b,e,z].join('/')
    if(!memo.has(key))memo.set(key,threshold(n+e,Math.max(0,l-2*e),b,k,z))
    return memo.get(key)
  }
  // (1+theta)<=5, so 10^l always exceeds the wealth when l>0.
  const t=last(l+1,i=>i===0||log(300)>=i*Math.LN10,i=>exact(300,0,10n**BigInt(i)))
  const b=last(10000,i=>log(i)>=cutoff,i=>exact(i,0,200n))
  const e=last(l,i=>log(300,i)>=cutoff,i=>exact(300,i,200n))
  return [t,b,e]
}
function result(rows){
  return rows.map(([, ,n,r,l])=>{
    const a=n-r+l
    check(a>=2*l&&0<3*a&&3*a<100*l&&0<r&&r<=n)
    const q=frac(3*a,100*l)
    check(String(mul(q,frac(l,a)))==='3,100')
    const table=ks.map(k=>stats(n,l,k))
    return [a,q.map(Number),[0,1,2].map(j=>Math.max(...table.map(row=>row[j]))),table]
  })
}
function toy(){
  let leaves=0,paths=0,weighted=0,rotations=0,safe=0,edits=0
  // Each entry in sizes is a number of original tokens, including
  // single-token rows which have no deletion opportunities.
  for(const sizes of [[1],[2],[1,3,1],[5,2],[1,2,4,5],[2,2,2,2]]){
    const n=sizes.reduce((a,b)=>a+b),B=n-sizes.length,idx=[]
    for(let m of sizes)for(let j=1;j<m;j++)idx.push(j===1)
    for(const k of [-4,-1,0,2]){
      const [u,v]=odds(k);let e=frac(0,1),p=frac(0,1)
      for(let m=0;m<2**B;m++){
        const bits=idx.map((_,i)=>(m>>i)&1)
        let a=0,l=0,prob=frac(1,1),wealth=frac(1,1),frag=0,groups=0
        for(let i=0;i<B;i++){
          const start=idx[i]||!bits[i-1]
          const pn=start?(i+2*l+a+1)%8:(i%2?8:2)
          prob=mul(prob,frac(bits[i]?pn:8-pn,8))
          if(start){
            a++;l+=bits[i]
            wealth=mul(wealth,frac(8*(v+u*bits[i]),8*v+u*pn))
          }
        }
        let offset=0
        for(let t of sizes){
          const marks=bits.slice(offset,offset+t-1).join('')
          const pieces=marks.split('0')
          groups+=pieces.length
          frag+=pieces.filter(x=>x.length>0).length
          offset+=t-1
        }
        check(a<=groups&&l===frag&&groups===n-bits.reduce((a,b)=>a+b,0))
        e=add(e,mul(prob,wealth));p=add(p,prob);leaves++
      }
      check(String(e)==='1,1'&&String(p)==='1,1');paths++
    }
  }
  for(let n=2;n<=18;n++)for(let m=1;2*m<=n;m++){
    const hits=Array(n).fill(0)
    for(let s=0;s<n;s++){
      const mask=Array(n).fill(0)
      for(let d=0;d<m;d++){mask[(s+d*2)%n]=1;hits[(s+d*2)%n]++}
      check(mask.every((a,i)=>a*mask[(i+1)%n]===0)&&mask.reduce((x,y)=>x+y)===m);rotations++
    }
    check(hits.every(t=>t===m)&&String(mul(frac(3*n,100*m),frac(m,n)))==='3,100');weighted++
  }
  check(threshold(3,3,0,0,1n))
  // Boundary-only toy, off the tested grid: 7*7=(1+6)^2.
  check(threshold(2,2,0,0,7n,[6,1])&&!threshold(2,2,0,0,8n,[6,1]));safe++
  for(let n=1;n<=18;n++)for(let l=0;l<=n;l++)for(let b of [0,300,1000,5000,10000])for(let k of ks){
    const [a,q]=odds(k)
    const num=BigInt(a+q)**BigInt(l)*BigInt(10000*q)**BigInt(n)
    const den=7n*BigInt(q)**BigInt(l)*BigInt(10000*q+b*a)**BigInt(n)
    const z=num/den
    if(z>1n){check(threshold(n,l,b,k,z));check(!threshold(n,l,b,k,z+1n));if(z*den===num)safe++}
  }
  check(last(9,i=>i<=6,i=>3*i<=12)===4)
  check(last(9,i=>i<=2,i=>3*i<=12)===4)
  // 0=covered, 1=uncovered; all group-wise status changes.
  for(const [old,fresh] of [[1,1],[1,2],[2,1]])for(let x=0;x<=old;x++)for(let y=0;y<=fresh;y++){
    check(x-y<=2&&old-fresh<=1);edits++
  }
  return [leaves,paths,weighted,rotations,edits,safe]
}
return {pre,result,toy}
})(hash)
const args=process.argv.slice(2),flag=args[0]
if(args.length!==1||!['--full','--toys'].includes(flag))throw Error('use --toys or --full')
const toys=calc.toy()
if(JSON.stringify(toys)!=='[1244,24,81,1014,16,1]')throw Error('toy check')
console.log('toy checks passed',toys)
if(flag==='--full'){
  const files=['c107-budgets','c110-corroboration'].map(name=>read(join(__dirname,'..',name,'expected.jsonl'),'utf8'))
  const position=calc.pre(...files),score=calc.result(position)
  const observed=JSON.stringify(position)+'\n'+JSON.stringify(score)+'\n'
  const expected=read(join(__dirname,'expected.jsonl'),'utf8')
  if(hash(expected)!=='cd3c6e0543df9caa919a5e17f38cf7068f030da2c53acbd76d90d090edcfad21'||observed!==expected)throw Error('aggregate mismatch')
  console.log('position and score matched',hash(observed))
}
