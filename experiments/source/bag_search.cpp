// A bag-of-letters substitution attack, strictly blind to reserved ciphertext.
// Given reference Hebrew and a training ciphertext (integer alphabet represented
// by A-Z,a), seek the one-to-one key maximizing a smoothed word-bag likelihood.
// g++ -std=c++17 -O3 bag_search.cpp -o bag_search
#include <algorithm>
#include <array>
#include <cmath>
#include <cstdint>
#include <iomanip>
#include <iostream>
#include <numeric>
#include <random>
#include <unordered_map>
#include <vector>
using namespace std;
constexpr int cap=30;
using Key=array<int,cap>;
using U=uint64_t;
struct Word {Key mult={}; U h=0; double mass=0,scale=0,part=0,value=0;};
struct Entry {int w,d;};
struct Step {U h; double value,part;};
int main(){
 ios::sync_with_stdio(false);
 int n,nref,ntrain,rep,nstep,nfix;U seed;
 if(!(cin>>n>>nref>>ntrain>>rep>>nstep>>nfix>>seed)||n>cap||n<2)return 1;
 mt19937_64 r(seed);uniform_real_distribution<double> unif(0,1);
 Key fixed;fixed.fill(-1);vector<int> free,options;
 for(int i=0;i<nfix;i++){int a,b;cin>>a>>b;fixed[a]=b;}
 for(int i=0;i<n;i++){if(fixed[i]<0)free.push_back(i); if(find(fixed.begin(),fixed.end(),i)==fixed.end())options.push_back(i);}
 if(free.size()<2||free.size()!=options.size())return 2;
 U rv[cap];double prior[cap]={},freq[cap]={};
 for(int i=0;i<n;i++)rv[i]=r();
 unordered_map<U,double> ref;ref.reserve(2*nref);double nt=0,nc=0;
 for(int j=0;j<nref;j++){
   int ct,len;cin>>ct>>len;U h=0;
   for(int k=0;k<len;k++){int a;cin>>a;h+=rv[a];prior[a]+=ct;nc+=ct;}
   ref[h]+=ct;nt+=ct;
 }
 if((int)ref.size()!=nref)return 3; // perfect hash check on reference
 for(int i=0;i<n;i++)prior[i]=log(prior[i]/nc);
 for(auto& kv:ref)kv.second=kv.second/nt*(.85/.15);
 vector<Word> words(ntrain);double totalw=0;
 vector<Entry> adj[cap][cap];
 for(int j=0;j<ntrain;j++){
   Word& w=words[j];int ct,len;cin>>ct>>len;
   w.mass=sqrt((double)ct);totalw+=w.mass;
   for(int k=0;k<len;k++){int a;cin>>a;w.mult[a]++;freq[a]+=w.mass;}
   w.scale=lgamma(len+1.0);for(int k=0;k<n;k++)w.scale-=lgamma(w.mult[k]+1.0);
   for(auto i:free)for(auto k:free)if(i<k && w.mult[i]!=w.mult[k])adj[i][k].push_back({j,w.mult[i]-w.mult[k]});
 }
 auto value=[&](const Word&w,U h,double part){
   auto z=ref.find(h);return w.mass*(z==ref.end()?part:log(exp(part)+z->second));
 };
 vector<Step> buffer(ntrain);
 for(int run=0;run<rep;run++){
   Key key=fixed;
   vector<int> src=free,dst=options;
   if(run==0){
     stable_sort(src.begin(),src.end(),[&](int a,int b){return freq[a]>freq[b];});
     stable_sort(dst.begin(),dst.end(),[&](int a,int b){return prior[a]>prior[b];});
   }else shuffle(dst.begin(),dst.end(),r);
   for(size_t i=0;i<src.size();i++)key[src[i]]=dst[i];
   auto init=[&](){
     double score=0;
     for(auto&w:words){
       w.h=0;w.part=w.scale;
       for(int i=0;i<n;i++)if(w.mult[i]){
          w.h+=rv[key[i]]*w.mult[i];w.part+=prior[key[i]]*w.mult[i];
       }
       w.value=value(w,w.h,w.part);
       score+=w.value;
     }return score;
   };
   double score=init(),best=score;Key bestkey=key;
   auto modify=[&](int i,int k,bool commit){
     if(i>k)swap(i,k);
     const auto& which=adj[i][k];
     if(commit){
       for(size_t h=0;h<which.size();h++){
         Word&w=words[which[h].w];const auto& b=buffer[h];w.h=b.h;w.value=b.value;w.part=b.part;
       }
       swap(key[i],key[k]);return 0.;
     }
     U dh=rv[key[k]]-rv[key[i]];double dp=prior[key[k]]-prior[key[i]],d=0;
     for(size_t h=0;h<which.size();h++){
       const auto&e=which[h];const auto&w=words[e.w];auto&b=buffer[h];
       b.h=w.h+e.d*dh;b.part=w.part+e.d*dp;b.value=value(w,b.h,b.part);d+=b.value-w.value;
     }return d;
   };
   double temp=totalw*.018;
   for(int j=0;j<nstep;j++){
     int i=free[r()%free.size()],k=free[r()%free.size()];if(i==k)continue;
     double d=modify(i,k,false),t=temp*exp(-6.0*j/nstep);
     if(d>0||log(unif(r))*t<d){
       modify(i,k,true);score+=d;
       if(score>best){best=score;bestkey=key;}
     }
   }
   key=bestkey;score=init();
   for(int z=0;z<100;z++){
     double d=1e-6;int a=-1,b=-1;
     for(auto i:free)for(auto k:free)if(i<k){
       double alt=modify(i,k,false);if(alt>d){d=alt;a=i;b=k;}
     }
     if(a<0)break;
     modify(a,b,false);modify(a,b,true);score+=d;
   }
   double check=init();if(abs(check-score)>1e-5)return 4;
   cout<<setprecision(15)<<check;for(int i=0;i<n;i++)cout<<" "<<key[i];cout<<"\n"<<flush;
 }
}
