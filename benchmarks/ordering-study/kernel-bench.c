#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <dlfcn.h>
#include <time.h>
typedef int (*Eval)(const int64_t*,int64_t*);
static int64_t inputs[1024][32];
static volatile uint64_t sink;
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+t.tv_nsec*1e-9;}
static int cmp(const void *a,const void *b){double x=*(const double*)a,y=*(const double*)b;return (x>y)-(x<y);}
static uint32_t seed=85133;
static uint32_t rnd(void){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed;}
int main(int argc,char **argv){
 if(argc!=3)return 2;
 Eval f[2];void *h[2];
 for(int k=0;k<2;k++){
  h[k]=dlopen(argv[k+1],RTLD_NOW|RTLD_LOCAL);if(!h[k]){puts(dlerror());return 1;}
  *(void **)(&f[k])=dlsym(h[k],"kh_eval");if(!f[k])return 1;
 }
 for(unsigned scenario=0;scenario<3;scenario++){
  for(unsigned j=0;j<1024;j++){
   int64_t *v=inputs[j];for(unsigned i=0;i<32;i++)v[i]=0;
   v[0]=scenario==0?300000:scenario==1?299000+(j%21)*100:rnd()%3600000;
   v[1]=10000;v[2]=5000;v[3]=100;v[9]=4;v[10]=1;
   for(unsigned k=11;k<27;k+=2){v[k]=(k*12345)%3600000;v[k+1]=10000;}
  }
  for(unsigned j=0;j<1024;j++){
   int64_t a[128],b[128];int x=f[0](inputs[j],a),y=f[1](inputs[j],b);
   if(x||y)return 1;
   for(unsigned i=0;i<128;i++)if(a[i]!=b[i])return 1;
  }
  double ts[2][7];uint64_t expected=0;
  for(unsigned t=0;t<7;t++)for(unsigned k=0;k<2;k++){
   unsigned m=(k+t)%2;uint64_t sum=0;double start=now();
   for(unsigned j=0;j<65536;j++){
    int64_t o[128];int status=f[m](inputs[j&1023],o);
    sum+=(uint64_t)status+(uint64_t)o[0]+(uint64_t)o[90];
   }
   double end=now();sink=sum;
   if(!t&&!k)expected=sum;
   if(sum!=expected)return 1;
   ts[m][t]=(end-start)*1e9/65536;
  }
  for(unsigned m=0;m<2;m++)qsort(ts[m],7,sizeof(double),cmp);
  printf("%s original_ns %.2f cached_ns %.2f original_range %.2f-%.2f cached_range %.2f-%.2f\n",
   scenario==0?"repeat":scenario==1?"adjacent":"random",ts[0][3],ts[1][3],ts[0][0],ts[0][6],ts[1][0],ts[1][6]);
 }
 for(unsigned k=0;k<2;k++)dlclose(h[k]);
 return 0;
}
