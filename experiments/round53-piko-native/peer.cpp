#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <numeric>
#include <string>
#include <vector>
using namespace std;
using B=uint64_t;
struct G{int lo,hi; unsigned need;};
struct V{int j,k;};
const int M=22;
vector<G> gs;
vector<vector<B>> ok(M*M);
int words, best=-1;
array<int,M> key, sol;
long long nodes;
int search(const vector<B>& live, unsigned unassigned,unsigned unused,int depth){
 ++nodes;
 int score=0,upper=0;
 array<int,M> rank={};
 vector<int> still;
 for(int i=0;i<(int)gs.size();i++){
   auto g=gs[i];bool some=false;
   for(int j=g.lo;j<g.hi&&!some;j++) some=bool(live[j]);
   if(!some)continue;
   unsigned src=g.need&unassigned;
   upper++;
   if(!src)score++;
   else{
    still.push_back(i);
    while(src){int u=countr_zero(src);src&=src-1;rank[u]++;}
   }
 }
 if(score>best){
   best=score; sol=key;
   unsigned q=unused;
   for(int u=0;u<M;u++)if(sol[u]<0){sol[u]=countr_zero(q);q&=q-1;}
 }
 if(upper<=best) return score;
 int u=max_element(rank.begin(),rank.end())-rank.begin();
 struct Try{int v,ub;vector<B> data;};
 vector<Try> trials; trials.reserve(M-depth);
 for(unsigned cand=unused;cand;cand&=cand-1){
   int v=countr_zero(cand);
   auto& mask=ok[u*M+v];
   vector<B> tmp(words);
   int n=score;
   for(int k:still){
      G g=gs[k];bool nz=false;
      for(int j=g.lo;j<g.hi;j++){
         B w=live[j]&mask[j];tmp[j]=w;nz|=bool(w);
      }
      n+=nz;
   }
   if(n>best){ // preserve fully resolved groups in future scoring
     if(score)for(auto g:gs)if(!(g.need&unassigned))
          for(int j=g.lo;j<g.hi;j++)tmp[j]=live[j];
     trials.push_back({v,n,move(tmp)});
   }
 }
 sort(trials.begin(),trials.end(),[](const auto& a,const auto& b){return a.ub>b.ub;});
 for(auto& t:trials)if(t.ub>best){
   key[u]=t.v;
   search(t.data,unassigned&~(1u<<u),unused&~(1u<<t.v),depth+1);
   key[u]=-1;
 }
 return best;
}
int main(int argc,char**argv){
 if(argc!=2)return 2; ifstream in(argv[1]);
 int n,m,h,flag,k,c;in>>n>>m;if(m!=M)return 3;
 vector<array<int,M>> sources, destinations;
 vector<vector<array<int,M>>> groups;
 for(int i=0;i<n;i++){
   in>>h>>flag>>k>>c;if(h!=i||(!flag&&c))return 4;
   array<int,M> us;us.fill(-1); unsigned mask=0;
   for(int s=0;s<k;s++){in>>us[s];--us[s];mask|=1u<<us[s];}
   if(c){
    vector<array<int,M>> gg;
    for(int x=0;x<c;x++){
      array<int,M> out;out.fill(-1); unsigned omask=0;
      for(int s=0;s<k;s++){int v;in>>v;--v;out[us[s]]=v;omask|=1u<<v;}
      if(popcount(omask)==k)gg.push_back(out);
    }
    int sz=(int(gg.size())+63)/64;
    if(sz){groups.push_back(move(gg));gs.push_back({words,words+sz,mask});words+=sz;}
   }
 }
 for(auto& a:ok)a.resize(words);
 vector<B> initial(words);
 for(int g=0;g<(int)gs.size();g++){
   int x=0;
   for(auto& row:groups[g]){
     array<int,M> inv;inv.fill(-1);
     for(int u=0;u<M;u++)if(row[u]>=0)inv[row[u]]=u;
     int slot=gs[g].lo+x/64;B bit=B(1)<<(x%64);x++;
     initial[slot]|=bit;
     for(int u=0;u<M;u++){
       if(row[u]>=0)ok[u*M+row[u]][slot]|=bit;
       else for(int v=0;v<M;v++)if(inv[v]<0)ok[u*M+v][slot]|=bit;
     }
   }
 }
 key.fill(-1);
 search(initial,(1u<<M)-1,(1u<<M)-1,0);
 int checked=0;for(auto& group:groups) for(auto& row:group){
  bool match=true;
  for(int u=0;u<M;u++)if(row[u]>=0&&row[u]!=sol[u]){match=false;break;}
  if(match){checked++;break;}
 }
 cout<<best<<" direct="<<checked<<" nodes="<<nodes<<" groups="<<groups.size()<<endl;
 return checked!=best;
}
