/* Read frozen projection lines via stdin and audit by rowwise Levenshtein.
   Every item is an ASCII d/l/o sequence, '-' denotes empty; no text meaning. */
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <stddef.h>
enum { MAXSIG = 4096, MAXPANELS = 300 };
typedef struct { char s[MAXSIG]; int n, hist[3]; } Word;
static Word pages[MAXPANELS], target, named;
static void scan(Word *w) {
    int got = scanf("%4095s", w->s);
    if(got!=1) exit(20);
    if(w->s[0]=='-') w->s[0]='\0';
    w->n=(int)strlen(w->s);
    memset(w->hist,0,sizeof(w->hist));
    for(int i=0;i<w->n;i++){
        const char ch=w->s[i];
        if(ch!='o'&&ch!='l'&&ch!='d')exit(21);
        w->hist[ch=='o'?0:ch=='l'?1:2]++;
    }
}
static int lower(const Word *a,const Word *b){
    int p=0,m=0;
    for(int t=0;t<3;t++){
        int dx=a->hist[t]-b->hist[t];
        if(dx>0) p+=dx; else m-=dx;
    }
    return p>m?p:m;
}
static int ed(const Word *a,const Word *b) {
    int x[MAXSIG],y[MAXSIG], *old=x, *cur=y, *swap;
    for(int j=0;j<=b->n;j++)old[j]=j;
    for(int i=1;i<=a->n;i++){
        cur[0]=i;
        for(int j=1;j<=b->n;j++){
            int z=old[j-1]+(a->s[i-1]!=b->s[j-1]);
            int v=old[j]+1; if(v<z)z=v;
            v=cur[j-1]+1; if(v<z)z=v;
            cur[j]=z;
        }
        swap=old;old=cur;cur=swap;
    }
    return old[b->n];
}
int main(void){
    int ns,np,nt;
    if(scanf("%d%d%d",&ns,&np,&nt)!=3||ns<1||ns>6||np<1||np>MAXPANELS||nt<1)return 3;
    for(int s=0;s<ns;s++) {
        for(int p=0;p<np;p++)scan(&pages[p]);
        int ni;
        if(scanf("%d",&ni)!=1||ni<0||ni>=np)return 4;
        named=pages[ni];
        for(int t=0;t<nt;t++){
            scan(&target);
            int baseline=ed(&target,&named),best=baseline;
            printf("%d",baseline);
            if(!t){
                for(int p=0;p<np;p++){
                    int v=ed(&target,&pages[p]);
                    if(v<best)best=v;
                    printf(" %d",v);
                }
            } else {
                for(int p=0; p<np;p++) {
                    if(p==ni||lower(&target,&pages[p])>=best)continue;
                    int v=ed(&target,&pages[p]);
                    if(v<best)best=v;
                }
            }
            printf(" %d\n",best);
        }
    }
    return 0;
}
