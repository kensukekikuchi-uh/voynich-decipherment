// Exact full-history, non-overlapping LZ reachability. No external libraries.
// Input: number and integer-coded comparator + list of source requests (length, F, B bounds).
// A request is not a plaintext. It only asks what intervals a necessary inequality allows.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <iostream>
#include <numeric>
#include <random>
#include <set>
#include <unordered_map>
#include <vector>
using namespace std;
using V=vector<int>;
using I=uint64_t;
struct Req {int n,x,y;};
const V P={75,80,90,100,120};
int ceilpct(int n,int pct){return (n*pct+99)/100;}
struct Frontier {
 int n;
 unordered_map<int,V> end;
 unordered_map<int,pair<int,int>> minimum;
 Frontier(const V&a,const set<int>&caps,const set<int>&lens):n(a.size()){
  assert(n>0 && n<3000000 && !caps.empty() && !lens.empty());
  for(int z:a)assert(z>=0 && z<(1<<20));
  vector<vector<pair<int,int>>> events(n);
  // j records to be enabled exactly when the initial boundary s is moved left to j.
  V prev2(n,-1),prev3(n,-1);
  unordered_map<I,int> pairs,triples;
  for(int i=0;i+1<n;i++){
   I k=(I(a[i])<<20) + a[i+1];
   if(pairs.count(k))prev2[i]=pairs[k];
   pairs[k]=i;
   int j=prev2[i]; if(j==i-1 && j>=0)j=prev2[j];
   int longest=1;
   if(j>=0){assert(j<=i-2);events[j].emplace_back(i,i+2);longest=2;}
   if(i+2==n)continue;
   k=(k<<20)+a[i+2];
   if(triples.count(k))prev3[i]=triples[k];
   triples[k]=i;
   for(int q=prev3[i];q>=0;q=prev3[q]){
    int cap=min(i-q,n-i);
    if(cap<=longest || cap<3 || a[i+longest]!=a[q+longest])continue;
    int z=3;
    while(z<cap && a[q+z]==a[i+z])z++;
    if(z>longest){
     events[q].emplace_back(i,i+z);
     longest=z;
     if(i+z==n)break;
    }
   }
  }
  V jump(n+1),reached(n+1),validLens;
  iota(jump.begin(),jump.end(),1);jump[n]=n;
  vector<pair<int,int*>> outs;
  for(int b:caps){assert(b>=0);end[b]=V(n+1,n);outs.emplace_back(b,end[b].data());}
  for(int k:lens)if(k<=n){validLens.push_back(k);minimum[k]={n+1,-1};}
  const int maxB=*caps.rbegin();
  vector<pair<int,int>> best(validLens.size(),{n+1,-1});
  int count=0;
  for(int s=n-1;s>=0;s--){
   for(auto [from,to]:events[s]){assert(jump[from]<to);jump[from]=to;}
   while(count<int(validLens.size()) && validLens[count]+s<=n)count++;
   // Once all intervals of the largest length were seen below a known phrase count, a
   // better candidate at this s only needs the previous best minus one reach step.
   int need=maxB;
   if(count)need=max(need,best[count-1].first);
   int v=s,t=0;reached[0]=s;
   while(v<n && t<need){ v=jump[v]; reached[++t]=v;}
   for(auto [b,ptr]:outs)ptr[s]=b<=t?reached[b]:n;
   for(int i=0;i<count;i++){
    int u=min(t,best[i].first);
    if(reached[u]<s+validLens[i])continue;
    int lo=int(lower_bound(reached.begin(),reached.begin()+u+1,s+validLens[i])-reached.begin());
    if(lo<=best[i].first)best[i]={lo,s};
   }
  }
  for(size_t i=0;i<validLens.size();i++){
   assert(best[i].first<=validLens[i] && best[i].second>=0);
   minimum[validLens[i]]=best[i];
  }
 }
};
struct Range {
 V tree;int b;
 explicit Range(const V&rev){
  int n=rev.size()-1;b=1;while(b<n+1)b*=2;
  tree.resize(2*b,n+1);
  for(int i=0;i<=n;i++)tree[b+i]=n-rev[n-i];
  for(int i=b-1;i>0;i--)tree[i]=min(tree[2*i],tree[2*i+1]);
 }
 int find(int lo,int hi,int val,int i,int l,int r)const{
  if(hi<l || r<lo || tree[i]>val)return -1;
  if(l==r)return l;
  int m=(l+r)/2;
  int z=find(lo,hi,val,2*i+1,m+1,r);
  return (z<0)?find(lo,hi,val,2*i,l,m):z;
 }
};
struct Answer {
 int best,at,singleF,singleR;
 vector<array<int,7>> floors;
};
Answer solve(const Frontier&f,const Frontier&r,const Req&q){
 const V &a=f.end.at(q.x),&b=r.end.at(q.y);
 int n=f.n;assert(n==r.n);
 Range tree(b);
 Answer z{0,0,0,0,{}};
 for(int s=0;s<n;s++){
  z.singleF=max(z.singleF,a[s]-s);
  z.singleR=max(z.singleR,b[s]-s);
  if(a[s]-s<=z.best)continue;
  int e=tree.find(s+z.best+1,a[s],s,1,0,tree.b-1);
  if(e>=0){z.at=s;z.best=e-s;}
 }
 for(int pct:P){
  int d=ceilpct(q.n,pct);if(d>n)continue;
  int cnt=0,first=-1;
  for(int s=0;s+d<=n;s++)if(a[s]>=s+d && b[n-s-d]>=n-s){
   if(!cnt)first=s;
   cnt++;
  }
  auto [m,i]=f.minimum.at(d);auto [k,j]=r.minimum.at(d);
  z.floors.push_back({d,cnt,first,m,i,k,n-j-d});
 }
 return z;
}
void dump(const Answer&z){
 cout<<z.best<<" "<<z.at<<" "<<z.singleF<<" "<<z.singleR<<" "<<z.floors.size();
 for(auto a:z.floors)for(int y:a)cout<<" "<<y;
 cout<<"\n";
}
// Independent dynamic program for a *given finite interval*, no outside dictionary.
int brute(const V&a,int l,int r){
 V d(r+1,r+1);d[l]=0;
 for(int i=l;i<r;i++){
  d[i+1]=min(d[i+1],d[i]+1);
  for(int j=l;j<i;j++)for(int k=0;i+k<r && j+k<i && a[i+k]==a[j+k];k++)
   d[i+k+1]=min(d[i+k+1],d[i]+1);
 }
 return d[r];
}
int check(const V&a){
 int n=a.size();set<int> budgets,lens;
 for(int i=1;i<=n;i++){budgets.insert(i);lens.insert(i);}
 V rev(a.rbegin(),a.rend());Frontier f(a,budgets,lens),r(rev,budgets,lens);
 vector<V> left(n+1,V(n+1)),right=left;
 for(int i=0;i<n;i++)for(int j=i+1;j<=n;j++){
  int z=brute(a,i,j);int b=brute(rev,n-j,n-i);
  left[i][j]=z;right[i][j]=b;
  for(int k:budgets){
   assert((f.end.at(k)[i]>=j)==(k>=z));
   assert((r.end.at(k)[n-j]>=n-i)==(k>=b));
  }
 }
 for(int d:lens){
  pair<int,int> bestL={n+1,-1},bestR=bestL;
  for(int s=0;s+d<=n;s++){
   bestL=min(bestL,make_pair(left[s][s+d],s));
   bestR=min(bestR,make_pair(right[s][s+d],n-s-d));
  }
  assert(f.minimum.at(d)==bestL && r.minimum.at(d)==bestR);
 }
 int c=0;
 for(int i:budgets)for(int j:budgets){
  Req q{n,i,j};Answer z=solve(f,r,q);
  int best=0,at=-1;
  for(int s=0;s<n;s++)for(int e=s+1;e<=n;e++){
   if(left[s][e]<=i && right[s][e]<=j && e-s>best){best=e-s;at=s;}
  }
  assert(z.best==best && z.at==at);
  for(auto w:z.floors){
   int d=w[0],num=0,first=-1;
   for(int s=0;s+d<=n;s++)if(left[s][s+d]<=i && right[s][s+d]<=j){
    if(num==0)first=s;
    num++;
   }
   assert(w[1]==num && w[2]==first);
  }
  c++;
 }
 return c;
}
int main(int argc,char**argv){
 ios::sync_with_stdio(false);cin.tie(nullptr);
 if(argc==2 && string(argv[1])=="--check"){
  long c=0,m=0;
  for(int n=1;n<=9;n++)for(int p=0;p<(1<<n);p++){
   V v;for(int i=0;i<n;i++)v.push_back((p>>i)&1);
   c+=check(v);m++;
  }
  mt19937 gen(141107);
  for(int n=10;n<=24;n++)for(int v=0;v<8;v++){
   V x;for(int i=0;i<n;i++)x.push_back(gen()%(2+v%5));
   c+=check(x);m++;
  }
  cout<<m<<" "<<c<<"\n";return 0;
 }
 int n,t;if(!(cin>>n>>t))return 1;
 V a(n);for(int&k:a)cin>>k;
 vector<Req> requests(t);set<int> capsL,capsR,len;
 for(Req&q:requests){cin>>q.n>>q.x>>q.y;assert(cin && q.n>0);
  capsL.insert(q.x);capsR.insert(q.y);
  for(int pct:P)len.insert(ceilpct(q.n,pct));
 }
 Frontier f(a,capsL,len);reverse(a.begin(),a.end());Frontier r(a,capsR,len);
 for(auto&q:requests)dump(solve(f,r,q));
}

