#include <stdint.h>
#include <stdbool.h>
#include <stdio.h>
#include <time.h>
#include <string.h>
#include <stdlib.h>
#include <assert.h>
#include <dlfcn.h>
typedef int64_t I;
typedef const char *S;
typedef bool (*one)(S,size_t);
typedef bool (*two)(S,size_t,S,size_t);
typedef I (*token)(size_t);
typedef I (*keep)(I,I);
typedef I (*limit)(I,I,I);
typedef bool (*fits)(I,I,I);
static S tools[]={"read","edit","bash","mcp__github__search_code","mcp__google_drive__list","invalid tool","write","grep"};
static S pats[]={"read","*","b*","mcp__github__*","mcp__slack__*","*tool","edit","g*p"};
static S specs[]={"git status *","git diff *","npm run *","cat *","echo *","cargo test:*","git * --stat","ls *"};
static S cmds[]={"git status","git diff -- src/agent.zig","npm run build >build.log","cat src/main.zig | head","echo $(date)","cargo test --lib 2>/dev/null","git diff --stat","ls -la 'src/sub dir' > files.txt"};
static size_t t[8],p[8],s[8],c[8];
static double now(void){struct timespec ts;clock_gettime(CLOCK_MONOTONIC_RAW,&ts);return ts.tv_sec*1e9+ts.tv_nsec;}
#define LOOP(expr) for(int j=0;j<N;j++){int a=j&7,b=(j>>3)&7;sum+=(expr);}
enum {N=262144};
static double run(int k,void *fn,I *check){
 I sum=0;
 double start=now();
 switch(k){
 case 0: LOOP(((one)fn)(tools[a],t[a])) break;
 case 1: LOOP(((two)fn)(specs[a],s[a],cmds[b],c[b])) break;
 case 2: LOOP(((one)fn)(cmds[a],c[a])) break;
 case 3: LOOP(((one)fn)(cmds[a],c[a])) break;
 case 4: LOOP(((two)fn)(pats[a],p[a],tools[b],t[b])) break;
 case 5: LOOP(((token)fn)(j)) break;
 case 6: LOOP(((keep)fn)(j,2*j)) break;
 case 7: LOOP(((limit)fn)(j,128000,16384)) break;
 case 8: LOOP(((fits)fn)(128000,j,16384)) break;
 }
 double elapsed=now()-start;*check=sum;return elapsed/N;
}
int main(){
 for(int i=0;i<8;i++){t[i]=strlen(tools[i]);p[i]=strlen(pats[i]);s[i]=strlen(specs[i]);c[i]=strlen(cmds[i]);}
 S names[]={"valid","command","substitution","redirect","wildcard","tokens","keep","limit","fits"};
 void *lib[]={dlopen("./build/ref.so",RTLD_NOW),dlopen("./build/io.so",RTLD_NOW)};
 assert(lib[0]&&lib[1]);
 for(int round=0;round<62;round++){
 for(int n=0;n<9;n++){
 int k=(round+n)%9;
 double ns[2];I check[2];
 for(int j=0;j<2;j++){
 int i=j^(round&1);char buf[64];snprintf(buf,sizeof buf,"%s_%s",i?"io":"oi",names[k]);
 void *fn=dlsym(lib[i],buf);assert(fn);
 ns[i]=run(k,fn,&check[i]);}
 assert(check[0]==check[1]);
 if(round>=2)printf("[%d,\"%s\",%d,[%.6f,%.6f]]\n",1+(round-2)/6,names[k],round&1,ns[0],ns[1]);
 }}
}
