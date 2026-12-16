// Exhaust every permitted assignment directly. No fit, no pruning, no subset bounds.
#include <algorithm>
#include <array>
#include <bit>
#include <cstdint>
#include <iostream>
#include <limits>
#include <stdexcept>
#include <string>
#include <vector>
using I=long long;
using U=unsigned long long;
using H=std::array<unsigned short,46>;
constexpr I DIS=std::numeric_limits<I>::max()/4;
struct Pair {
    std::array<I,3> a{};
    int whole=0;
    std::vector<int> ds;
};
class Audit {
public:
    std::string name;
    int n=0,limit=0,ix[12]={},alias[12]={},classGroup[12]={};
    bool restrict=false;
    Pair scan[12][12];
    unsigned valid[12]={};
    std::array<I,3> obs={0,0,0},maxv={-DIS,-DIS,-DIS},minv={DIS,DIS,DIS};
    I secondMax=-DIS,secondMin=DIS;
    int pick[12]={};
    U total=0,both=0,bothMis=0,word=0,stem=0,full=0,overlapNonTie=0;
    std::array<U,3> higher{},ties{};
    std::array<std::array<U,13>,3> maxhist{};
    H observed{},lowSig{},highSig{};
    H signature()const{
        H h{};
        for(int i=0;i<n;i++)for(int v:scan[i][pick[i]].ds) h[v]++;
        return h;
    }
    void record(const std::array<I,3>& s,int match,int hit,int ws,int ss,int fs){
        ++total;
        word+=(ws==n);stem+=(ss==n);full+=(fs==n);
        both+=(hit==n);bothMis+=(hit==n&&match==0);
        bool near=(std::abs(s[0]-obs[0])<=limit);
        if(near){
            if(s[0]!=obs[0] || signature()!=observed) ++overlapNonTie;
        }
        if(s[0]<minv[0]){secondMin=minv[0];lowSig=signature();}
        else if(s[0]>minv[0] && s[0]<secondMin) secondMin=s[0];
        else if(s[0]==minv[0]&& signature()!=lowSig) throw std::runtime_error("minimum tie composition");
        if(s[0]>maxv[0]){secondMax=maxv[0];highSig=signature();}
        else if(s[0]<maxv[0] && s[0]>secondMax) secondMax=s[0];
        else if(s[0]==maxv[0]&&signature()!=highSig) throw std::runtime_error("maximum tie composition");
        for(int j=0;j<3;j++){
            if(s[j]<minv[j])minv[j]=s[j];
            higher[j]+=(s[j]>obs[j]);ties[j]+=(s[j]==obs[j]);
            if(s[j]>maxv[j]){maxv[j]=s[j];maxhist[j].fill(0);}
            if(s[j]==maxv[j])++maxhist[j][match];
        }
    }
    void step(int p,unsigned remain,std::array<I,3> v,int mt,int h,int w,int s,int f){
        if(remain==0){if(p!=n)throw std::runtime_error("mask"); record(v,mt,h,w,s,f);return;}
        unsigned use=remain & valid[p];
        while(use){
            unsigned bit=use&-use;
            use^=bit;
            int j=std::countr_zero(bit);pick[p]=j;
            const Pair& a=scan[p][j];
            step(p+1,remain^bit,{v[0]+a.a[0],v[1]+a.a[1],v[2]+a.a[2]},
                 mt+(alias[p]==alias[j]),h+(a.a[1]>0&&a.a[2]>0),w+(a.a[1]>0),s+(a.a[2]>0),f+(a.whole>0));
        }
    }
    void prep(){
        for(int i=0;i<n;i++){
            int l=0;
            for(int j=0;j<n;j++){
                if(!restrict || classGroup[i]==classGroup[j])valid[i]|=(1u<<j);
                l=std::max(l,(int)scan[i][j].ds.size());
            }
            limit+=l;
            for(int j=0;j<3;j++)obs[j]+=scan[i][i].a[j];
            pick[i]=i;
        }
        observed=signature();
    }
    void report(){
        if(overlapNonTie!=0)throw std::runtime_error("ambiguous rank interval");
        if(secondMin!=DIS && secondMin-minv[0]<=limit)throw std::runtime_error("overlapping minimum interval");
        if(secondMax!=-DIS && maxv[0]-secondMax<=limit)throw std::runtime_error("overlapping maximum interval");
        for(int k=0;k<3;k++){
            std::cout<<name<<'\t'<<n<<'\t'<<restrict<<'\t'<<total<<'\t'<<word<<'\t'<<stem<<'\t'<<full<<'\t'<<both<<'\t'<<bothMis;
            std::cout<<'\t'<<(k==0?"rare":k==1?"shared_terms":"shared_stems") <<'\t' <<obs[k]<<'\t'<<minv[k]<<'\t'<<maxv[k]<<'\t'<<higher[k]<<'\t'<<ties[k];
            std::cout<<'\t'<<(higher[k]+ties[k])<<'\t';bool notfirst=false;
            for(int j=0;j<=n;j++)if(maxhist[k][j]){
                if(notfirst)std::cout<<',';
                std::cout<<j<<':'<<maxhist[k][j];notfirst=true;
            }
            std::cout<<'\t'<<limit<<'\t'<<(secondMin==DIS?0:secondMin-minv[0])<<'\t'<<(secondMax==-DIS?0:maxv[0]-secondMax)<<'\n';
        }
    }
};
int main(){
    std::ios::sync_with_stdio(false);
    std::cin.tie(nullptr);
    int ns;std::cin>>ns;
    std::cout<<"scenario\tn\tclass_condition\ttotal\tword_hit\tstem_hit\tfolio_hit\tboth_hit\tboth_all_wrong\tmetric\tobserved\tminimum\tmaximum\tstrict_above\ttied\tat_least\targmax_n_original_same_register\trare_max_terms\trare_min_gap_units\trare_max_gap_units\n";
    for(int t=0;t<ns;t++){
        Audit g;
        std::cin>>g.name>>g.n>>g.restrict;
        if(g.n<1||g.n>12) return 2;
        for(int i=0;i<g.n;i++)std::cin>>g.alias[i]>>g.classGroup[i];
        for(int i=0;i<g.n;i++)for(int j=0;j<g.n;j++){
            Pair& a=g.scan[i][j];int k;
            std::cin>>a.a[0]>>a.a[1]>>a.a[2]>>a.whole>>k;
            if(k<0||k>400)return 3;
            for(int r=0;r<k;r++){int x;std::cin>>x;if(x<1||x>45)return 4;a.ds.push_back(x);}
        }
        if(!std::cin)return 5;
        g.prep();g.step(0,(1u<<g.n)-1,{0,0,0},0,0,0,0,0);g.report();
    }
}
