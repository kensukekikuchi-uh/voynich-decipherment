// Independent exact A-gap / B-reorder verifier. Uses B start of X3 and runs
// left for X6, right for X3,X7,X4; enumerates all feasible C cuts.
#include <algorithm>
#include <array>
#include <iostream>
#include <set>
#include <string>
#include <vector>
using namespace std;
using Matrix=vector<vector<int>>;
using Cuts=array<int,8>;

bool lit(char x,char y,bool wild){
 return y!='#' && (x==y || (wild && x=='?'));
}
Matrix forward(const string& s,const string& c,bool wild){
 Matrix d(s.size()+1,vector<int>(c.size()+1));
 for(int i=int(s.size())-1;i>=0;--i)
  for(int j=int(c.size())-1;j>=0;--j)
   if(lit(s[i],c[j],wild))d[i][j]=d[i+1][j+1]+1;
 return d;
}
Matrix backward(const string& s,const string& c){
 Matrix d(s.size()+1,vector<int>(c.size()+1));
 for(int i=0;i<int(s.size());++i)
  for(int j=0;j<int(c.size());++j)
   if(lit(s[i],c[j],false))d[i+1][j+1]=d[i][j]+1;
 return d;
}
int most(const Matrix& s){
 int x=0;
 for(const auto& r:s)x=max(x,*max_element(r.begin(),r.end()));
 return x;
}
set<Cuts> solve(const string& a,const string& b,const string& c,int m){
 const int aN=a.size(),bN=b.size(),cN=c.size();
 Matrix ac=forward(a,c,true),bc=forward(b,c,false),bs=backward(b,c);
 const int maxA=most(ac),maxB=most(bc);
 vector<vector<vector<int>>> where(cN,vector<vector<int>>(maxA+1));
 for(int y=0;y<aN;++y)
  for(int x=0;x<cN;++x)
   for(int l=m;l<=ac[y][x];++l)where[x][l].push_back(y);
 set<array<int,6>> tails;
 set<Cuts> found;
 for(int k=2*m;k<=cN-5*m;++k)
  for(int b3=3*m;b3<=bN-4*m;++b3)
   for(int l3=m;l3<=min({bc[b3][k],cN-4*m-k,bN-3*m-b3});++l3){
    const int d=k+l3,b7=b3+l3;
    for(int g=d+3*m;g<=min(cN-m,d+maxB+2*maxA);++g){
     const int u6=min({bs[b3][g],g-d-2*m,b3-2*m,maxA});
     const int u7=min({bc[b7][g],bN-b7-2*m,maxA,cN-g});
     for(int l7=m;l7<=u7;++l7){
      if(where[g][l7].empty())continue;
      const int h=g+l7,b4=b7+l7;
      for(int l6=m;l6<=u6;++l6){
       const int f=g-l6;
       if(where[f][l6].empty())continue;
       const int late6=where[f][l6].back();
       for(int l4=max(m,f-d-maxA);l4<=min({bc[b4][d],f-d-m,bN-b4-m});++l4){
        const int e=d+l4,l5=f-e;
        if(where[e][l5].empty()||!tails.insert({k,d,e,f,g,h}).second)continue;
        for(const int u:where[e][l5]){
         const int after5=u+l5;
         for(int l1=m;l1<=min({late6-m-l7-after5,k-m,maxA});++l1){
          if(ac[after5+l1][g]<l7)continue;
          for(int j=max(l1,k-maxA);j<=k-m;++j){
           const int i=j-l1,l2=k-j;
           if(ac[after5][i]<l1 || where[j][l2].empty())continue;
           if(where[j][l2].front()+l2+m<=u)found.insert({i,j,k,d,e,f,g,h});
          }
         }
        }
       }
      }
     }
    }
   }
 return found;
}
int main(){
 int m; string a,b,c;
 while(cin>>m>>a>>b>>c){
  auto out=solve(a,b,c,m);
  cout<<out.size();
  for(auto v:out)for(int k:v)cout<<' '<<k;
  cout<<'\n';
 }
}
