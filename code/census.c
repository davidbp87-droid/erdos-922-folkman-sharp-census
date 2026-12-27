#include <stdio.h>
#include <stdint.h>
#include <string.h>
#include <stdlib.h>
// Folkman-sharp census: k(G)=max_H (|V(H)|-2*alpha(H)+2), sharp iff chi(G)=k(G).
// By Folkman's theorem chi(G)<=k(G), so sharp iff G is not (k-1)-colourable.
// Usage:
//   census N START END   labelled graphs on N vertices, edge-mask in [START,END)
//   census eval N MASK   single graph: print k, chi, sharp as JSON
static int n;
static uint16_t adjm[16];
static int order_[16], col_[16];
static int colorable_bt(int idx, int K){
    if(idx==n) return 1;
    int v=order_[idx]; int used=0; uint16_t nb=adjm[v];
    for(int u=0;u<n;u++) if((nb>>u&1)&&col_[u]>=0) used|=1<<col_[u];
    for(int c=0;c<K;c++) if(!(used>>c&1)){
        col_[v]=c;
        if(colorable_bt(idx+1,K)) return 1;
        col_[v]=-1;
    }
    return 0;
}
static int colorable(int K){
    if(K<=0) return n==0;
    if(K>=n) return 1;
    int deg[16];
    for(int i=0;i<n;i++){order_[i]=i;deg[i]=__builtin_popcount(adjm[i]);col_[i]=-1;}
    for(int i=0;i<n;i++)for(int j=i+1;j<n;j++)
        if(deg[order_[j]]>deg[order_[i]]){int t=order_[i];order_[i]=order_[j];order_[j]=t;}
    return colorable_bt(0,K);
}
static int compute_k(void){
    int Nmask=1<<n;
    static uint8_t alpha[65536];
    alpha[0]=0;
    for(int mask=1;mask<Nmask;mask++){
        int v=__builtin_ctz(mask);
        int without=mask^(1<<v);
        int rest=mask & ~((1<<v)|adjm[v]);
        int a=alpha[without], b=1+alpha[rest];
        alpha[mask]= a>b?a:b;
    }
    int k=-100;
    for(int mask=1;mask<Nmask;mask++){
        int val=__builtin_popcount(mask)-2*alpha[mask]+2;
        if(val>k)k=val;
    }
    return k;
}
int main(int argc,char**argv){
    if(argc>1 && strcmp(argv[1],"eval")==0){
        n=atoi(argv[2]);
        unsigned long long g=strtoull(argv[3],NULL,10);
        int edges[120][2]; int m=0;
        for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){edges[m][0]=i;edges[m][1]=j;m++;}
        memset(adjm,0,sizeof adjm);
        for(int e=0;e<m;e++) if(g>>e&1){
            int i=edges[e][0],j=edges[e][1];
            adjm[i]|=1<<j; adjm[j]|=1<<i;
        }
        int k=compute_k();
        int chi=0;
        for(int K=1;K<=n;K++) if(colorable(K)){chi=K;break;}
        printf("{\"n\": %d, \"mask\": %llu, \"k\": %d, \"chi\": %d, \"sharp\": %s}\n",
               n,g,k,chi,(chi==k)?"true":"false");
        return 0;
    }
    n=atoi(argv[1]);
    long long start=atoll(argv[2]), end=atoll(argv[3]);
    int edges[28][2]; int m=0;
    for(int i=0;i<n;i++)for(int j=i+1;j<n;j++){edges[m][0]=i;edges[m][1]=j;m++;}
    long long sharp_by_k[16]={0}, graphs_by_k[16]={0}, sharp_by_edges[29]={0};
    for(long long g=start;g<end;g++){
        memset(adjm,0,sizeof adjm);
        for(int e=0;e<m;e++) if(g>>e&1){
            int i=edges[e][0],j=edges[e][1];
            adjm[i]|=1<<j; adjm[j]|=1<<i;
        }
        int k=compute_k();
        graphs_by_k[k]++;
        int sharp = (k<=1) ? 1 : !colorable(k-1);
        if(sharp){sharp_by_k[k]++; sharp_by_edges[__builtin_popcountll(g)]++;}
    }
    printf("{\"n\": %d, \"start\": %lld, \"end\": %lld, \"graphs_by_k\": {",n,start,end);
    int first=1;
    for(int k=0;k<16;k++) if(graphs_by_k[k]){printf("%s\"%d\": %lld",first?"":", ",k,graphs_by_k[k]);first=0;}
    printf("}, \"sharp_by_k\": {");
    first=1;
    for(int k=0;k<16;k++) if(sharp_by_k[k]){printf("%s\"%d\": %lld",first?"":", ",k,sharp_by_k[k]);first=0;}
    printf("}, \"sharp_by_edges\": [");
    for(int e=0;e<=m;e++) printf("%s%lld",e?", ":"",sharp_by_edges[e]);
    printf("]}\n");
    return 0;
}
