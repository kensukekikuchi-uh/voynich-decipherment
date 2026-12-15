// Unknown homophone keys, state-constrained annealed substitution.
#include <algorithm>
#include <cstdio>
#include <numeric>
#include <iostream>
#include <cmath>
#include <iomanip>
#include <random>
#include <array>
#include <vector>
#include <string>
using namespace std;
constexpr int N=23; const string abc="abcdefghilmnopqrstuvxyz";
using Key=vector<int>;
struct Factor{int a,b,c;double w;};
int T,G;vector<int> counts,group;
vector<vector<int>> inv,slots,initial;
vector<Factor> fac;
double su[N],sb[N*N],st[N*N*N];
double term(const Factor& f,const Key &p){
  if(f.c>=0)return f.w*st[N*N*p[f.a]+N*p[f.b]+p[f.c]];
  if(f.b>=0)return f.w*sb[N*p[f.a]+p[f.b]];
  return f.w*su[p[f.a]];
}
double g(double n){return n>0?n*log2(n):0;}
double energy(const Key&p, double lambda){
  double s=0;for(auto &f:fac)s+=term(f,p);
  for(int z=0;z<G;z++){
    long ns[N]={};for(int i:slots[z])ns[p[i]]+=counts[i];
    for(long v:ns)s-=lambda*g(v);
  }
  return s;
}
void add(int a,int b,int c,double w){
  int r=fac.size();fac.push_back({a,b,c,w}); inv[a].push_back(r);
  if(b>=0&&b!=a)inv[b].push_back(r);if(c>=0&&c!=a&&c!=b)inv[c].push_back(r);
}
int main(int argc,char**argv){
  mt19937_64 gen(stoul(argv[1])); int R=stoi(argv[2]),steps=stoi(argv[3]);
  double reg=stod(argv[4]); cin>>T>>G;slots.resize(G);initial.resize(G);
  counts.resize(T);group.resize(T);inv.resize(T);
  for(int i=0;i<T;i++){
    int init;cin>>group[i]>>init; slots[group[i]].push_back(i); initial[group[i]].push_back(init);
  }
  for(double &x:su)cin>>x;for(double &x:sb)cin>>x;for(double &x:st)cin>>x;
  int M;cin>>M;
  double scale=0,nn=0;
  for(int v=0;v<M;v++){
    int a,b,c,w;cin>>a>>b>>c>>w;
    if(b<0){counts[a]+=w;nn+=w;}
    double weight=w*(b<0?.12:(c<0?.56:1.));scale+=weight;add(a,b,c,weight);
  }
  double lambda=reg*scale/max(nn,1.);
  vector<int> order(N);
  iota(order.begin(),order.end(),0);
  sort(order.begin(),order.end(),[](int a,int b){return su[a]>su[b];});
  uniform_real_distribution<double> z(0.,1.);
  vector<int> rank(N);for(int i=0;i<N;i++)rank[order[i]]=i;
  for(int r=0;r<R;r++){
    Key p(T);vector<array<int,N>> mass(G);
    for(int k=0;k<G;k++){
      vector<int>I=slots[k],J=initial[k];
      shuffle(I.begin(),I.end(),gen);shuffle(J.begin(),J.end(),gen);
      if(r%3!=2) {
        stable_sort(I.begin(),I.end(),[](int a,int b){return counts[a]>counts[b];});
        stable_sort(J.begin(),J.end(),[&](int a,int b){return rank[a]<rank[b];});
        // Mix frequency ranks to reflect varying table frequencies within each letter.
        if(r%3==1)for(int pos=0;pos<(int)J.size();pos++)swap(J[pos],J[min((int)J.size()-1,pos+(int)(gen()%13))]);
      }
      for(int l=0;l<(int)I.size();l++){p[I[l]]=J[l];mass[k][J[l]]+=counts[I[l]];}
    }
    double s=energy(p,lambda),best=s;Key pb=p;
    auto attempt=[&](int i,int j,double temp){
      int k=group[i];int x=p[i],y=p[j]; if(x==y||(!counts[i]&&!counts[j]))return false;
      double d=0;
      int a=mass[k][x],b=mass[k][y],a2=a+counts[j]-counts[i],b2=b+counts[i]-counts[j];
      d-=lambda*(g(a2)+g(b2)-g(a)-g(b));
      auto local=[&](){
        double v=0;for(int f:inv[i])v+=term(fac[f],p);
        for(int f:inv[j]){auto &a=fac[f];if(a.a!=i&&a.b!=i&&a.c!=i)v+=term(a,p);}
        return v;
      };
      d-=local();swap(p[i],p[j]);d+=local();
      if(d>1.e-7||(temp>0&&z(gen)<exp(d/temp))){
        mass[k][x]=a2;mass[k][y]=b2;s+=d;
        if(s>best){best=s;pb=p;} return true;
      } else {swap(p[i],p[j]); return false;}
    };
    vector<int> positive;for(int i=0;i<T;i++)if(counts[i])positive.push_back(i);
    for (int h=0;h<steps;h++) {
      int i=positive[gen()%positive.size()];
      auto &row=slots[group[i]];int j=row[gen()%row.size()];
      double temp = scale/(double)T * (r%2?1.4:.5) * pow(.001,(double)h/steps);
      attempt(i,j,temp);
    }
    p=pb;s=best;
    for(auto &m:mass)m.fill(0);for(int i=0;i<T;i++)mass[group[i]][p[i]]+=counts[i];
    for(int rr=0;rr<5;rr++){
      bool mv=false;
      for(int k=0;k<G;k++)for(int i:slots[k])for(int j:slots[k])if(i<j&&attempt(i,j,0))mv=true;
      if(!mv)break;
    }
    if(abs(s-energy(p,lambda))>1.e-4)return 5;
    cout<<fixed<<setprecision(8)<<s<<' ';for(int i:p)cout<<abc[i];cout<<endl;
  }
}
