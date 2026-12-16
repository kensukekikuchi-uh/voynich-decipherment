// Direct legal-partition upper-bound proof for historical substitution.
#include <algorithm>
#include <array>
#include <cassert>
#include <cstdint>
#include <fstream>
#include <iostream>
#include <limits>
#include <utility>
#include <vector>
using Mask=uint32_t;
constexpr int maxn=22;
struct Candidate { int q; Mask sources, targets; std::array<uint8_t, maxn> values; };
static int N, goal, windows;
static std::vector<Candidate> rec;
static std::array<std::vector<int>,maxn+1> stack;
static std::vector<std::vector<std::vector<int>>> blocks;
static std::vector<uint8_t> allowed;
static std::array<unsigned long long,maxn+1> visits{},cutUnion{},cutGrammar{},wins{};
static unsigned long long nearLegal=0;
int pop(Mask m){ return __builtin_popcount(m); }
int low(Mask m){ assert(m);return __builtin_ctz(m); }
void legalTest(int m, int poss, bool terminal, bool &leave){
    // Sum each physical line's highest number of active windows on one legal parse.
    // A partial substitution can only remove windows from the present mask.
    int upper=0;
    for(const auto& options:blocks) {
        int best=0;
        for(const auto& path:options) {
            int n=0;for(int x:path)n+=allowed[x];
            best=std::max(best,n);
        }
        upper+=best;
    }
    assert(0<=upper&&upper<=poss);
    if(upper<goal){++cutGrammar[m];leave=true;return;}
    if(terminal){++wins[m];leave=true;return;}
}
void descend(Mask unusedSource, Mask unusedTarget) {
    int m=pop(unusedSource);assert(m==pop(unusedTarget));
    visits[m]++;
    const auto& prev=stack[m];
    int count=0,last=-1;Mask active=0;
    std::array<int,maxn> freq{};
    for(int i:prev) {
        const auto&r=rec[i];
        if(r.q==last)continue;
        count++;last=r.q;
        Mask src=r.sources&unusedSource;active|=src;
        for(Mask p=src;p;p&=p-1)++freq[low(p)];
    }
    if(count<goal){cutUnion[m]++;return;}
    // The additional bound is evaluated near threshold or at an unconstrained
    // leaf; otherwise filtering by row count alone remains a valid relaxation.
    if(count<=goal+1 || !active){
        std::fill(allowed.begin(),allowed.end(),0);
        for(int i:prev)allowed[rec[i].q]=1;
        ++nearLegal;
        bool leave=false; legalTest(m,count,!active,leave);
        if(leave)return;
    }
    int x=-1;
    for(int j=0;j<N;j++)if((active&(1u<<j))&&(x<0||freq[j]>=freq[x]))x=j;
    assert(x>=0&&m>0);
    Mask mx=1u<<x;
    // Enumerate all remaining destination values; inverse check prevents a
    // candidate lacking x from already consuming the proposed destination.
    for(Mask p=unusedTarget;p;p&=p-1) {
        int y=low(p);Mask my=1u<<y;
        auto& next=stack[m-1];next.clear();
        for(int i:prev){
            const auto& r=rec[i];
            if((r.sources&mx)?(r.values[x]!=y):bool(r.targets&my))continue;
            next.push_back(i);
        }
        descend(unusedSource^mx,unusedTarget^my);
    }
}
int main(int argc,char**argv){
    if(argc!=4)return 2;
    std::ifstream rm(argv[1]), pg(argv[2]);goal=std::stoi(argv[3]);
    if(!(rm>>windows>>N)||!(N>=1&&N<=maxn))return 2;
    for(int j=0;j<windows;j++){
        int x, sel, cols, choices;
        rm>>x>>sel>>cols>>choices;assert(j==x);
        std::vector<int> from(cols);
        for(auto& u:from){rm>>u;--u;assert(u>=0&&u<N);}
        for(int c=0;c<choices;c++){
            Candidate r={};r.q=j;
            for(int s:from){int y=0;rm>>y;--y;assert(y>=0&&y<N);
                r.sources|=1u<<s;r.targets|=1u<<y;r.values[s]=y;
            }
            assert(pop(r.sources)==cols&&pop(r.targets)==cols);
            stack[N].push_back(rec.size());rec.push_back(r);
        }
    }
    int b=0;pg>>b;blocks.resize(b);
    for(auto& p:blocks){int k=0;pg>>k;assert(k>0);p.resize(k);
        for(auto& v:p){int n=0;pg>>n;v.resize(n);for(int& i:v){pg>>i;assert(0<=i&&i<windows);} }
    }
    assert(rm&&pg);allowed.resize(windows);
    Mask t=(1u<<N)-1;descend(t,t);
    for(int m=0;m<=N;m++)std::cout<<m<<"\t"<<visits[m]<<"\t"<<cutUnion[m]<<"\t"<<cutGrammar[m]<<"\t"<<wins[m]<<"\n";
    std::cerr<<"legal_bound_check="<<nearLegal<<"; goal="<<goal<<"; candidates="<<rec.size()<<"; windows="<<windows<<"\n";
}
