// Solve a 23-letter global permutation. No holdout or target plaintext is passed here.
#include <array>
#include <algorithm>
#include <iostream>
#include <random>
#include <cmath>
#include <iomanip>
#include <vector>
#include <cstdio>
using namespace std;
const string letters="abcdefghilmnopqrstuvxyz";
constexpr int N=23, N2=N*N, N3=N*N*N;
double u[N], b[N2], t[N3], su[N], sb[N2], st[N3];
using K=array<int,N>;
struct R {int i,j,k; double a;};
vector<R> term[N][N];
double val(const K& p) {
    double total=0;
    for (int i=0;i<N;i++){
        total+=.04*u[i]*su[p[i]];
        for(int j=0;j<N;j++){
            total+=.35*b[i*N+j]*sb[p[i]*N+p[j]];
            for(int k=0;k<N;k++)total+=t[i*N2+j*N+k]*st[p[i]*N2+p[j]*N+p[k]];
        }
    }
    return total;
}
double diff(const K& p,const K& q,int i,int j){
    double sc=.04*(u[i]-u[j])*(su[p[j]]-su[p[i]]);
    for (int k=0;k<N;k++) {
        sc+=.35*(b[i*N+k]*(sb[q[i]*N+q[k]]-sb[p[i]*N+p[k]])+
                 b[j*N+k]*(sb[q[j]*N+q[k]]-sb[p[j]*N+p[k]]));
        if(k!=i&&k!=j)sc+=.35*(b[k*N+i]*(sb[q[k]*N+q[i]]-sb[p[k]*N+p[i]])+
                 b[k*N+j]*(sb[q[k]*N+q[j]]-sb[p[k]*N+p[j]]));
    }
    for(const auto &r:term[i][j])
        sc+=r.a*(st[q[r.i]*N2+q[r.j]*N+q[r.k]]-st[p[r.i]*N2+p[r.j]*N+p[r.k]]);
    return sc;
}
template<size_t S> void read(double (&a)[S]){if(fread(a,sizeof(double),S,stdin)!=S)exit(1);}
int main(int argc, char **argv){
    mt19937_64 gen(stoul(argv[1]));int tries=stoi(argv[2]);
    uniform_real_distribution<double> z(0.0,1.);
    read(u);read(b);read(t);read(su);read(sb);read(st);
    for (int i=0;i<N;i++) for(int j=i+1;j<N;j++)
      for(int a=0;a<N;a++)for(int c=0;c<N;c++)for(int d=0;d<N;d++){
        double w=t[a*N2+c*N+d];
        if(w&&(a==i||a==j||c==i||c==j||d==i||d==j))term[i][j].push_back({a,c,d,w});
      }
    K source,target,byfreq;
    iota(source.begin(),source.end(),0);target=source;
    stable_sort(source.begin(),source.end(),[](int a,int b){return u[a]>u[b];});
    stable_sort(target.begin(),target.end(),[](int a,int b){return su[a]>su[b];});
    for(int i=0;i<N;i++)byfreq[source[i]]=target[i];
    double scale=accumulate(t,t+N3,0.0)+.35*accumulate(b,b+N2,0.0);
    for(int a=0;a<tries;a++){
      K p=byfreq;if(a%2)shuffle(p.begin(),p.end(),gen);
      double s=val(p);K best=p;double sbest=s;
      int steps=6200;
      for(int trial=0;trial<steps;trial++){
         int i=gen()%N,j=gen()%N;if(i==j)continue;if(i>j)swap(i,j);
         K q=p;swap(q[i],q[j]);double d=diff(p,q,i,j);
         double temp=max(0.01,scale*.024*pow(.00002,1.*trial/steps));
         if(d>0||z(gen)<exp(d/temp)){p=q;s+=d;if(s>sbest){sbest=s;best=p;}}
      }
      p=best;bool moved=true;
      while(moved){moved=false;for(int i=0;i<N;i++)for(int j=i+1;j<N;j++){
        K q=p;swap(q[i],q[j]);double d=diff(p,q,i,j);
        if(d>1.e-7){p=q;sbest+=d;moved=true;}
      }}
      if(abs(sbest-val(p))>1e-5) {cerr<<"invalid score";return 2;}
      cout<<fixed<<setprecision(8)<<val(p)<<" ";for(int j:p)cout<<letters[j];cout<<"\n";
    }
}

