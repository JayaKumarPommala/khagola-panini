#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <time.h>
enum { PREV,CUR,BODY,SOUL,NEG,REL,NAT,F };
typedef struct { uint16_t v[F]; unsigned valid; } State;
/* Each result has its own dependency and validity requirements. */
static const unsigned dep[5]={3,3,28,96,96};
#define NO __attribute__((noipa))
static NO unsigned node(const State *s,unsigned i) {
 unsigned p=s->v[PREV],c=s->v[CUR],b=s->v[BODY],a=s->v[SOUL],n=s->v[NEG];
 switch(i) {
 case 0:return (p==5&&c==3)||(p==4&&c==2)||(p==2&&c==4)||(p==3&&c==5);
 case 1:return (p==11&&c==7)||(p==7&&c==11)||(p==8&&c==0)||(p==0&&c==8);
 case 2:return (b&n)!=0&&(a&n)!=0;
 case 3:return s->v[REL]==2&&s->v[NAT]==2;
 default:return s->v[REL]==0&&s->v[NAT]==1;
 }
}
/* Low 5 bits are values, high 5 bits indicate known results. */
static NO unsigned full(const State *s) {
 unsigned out=0;
 for(unsigned i=0;i<5;i++) if((s->valid&dep[i])==dep[i])
  out|=(node(s,i)<<i)|(1u<<(i+5));
 return out;
}
static NO unsigned update(const State *s,unsigned old,unsigned dirty) {
 unsigned out=old;
 for(unsigned i=0;i<5;i++) if(dep[i]&dirty) {
  unsigned bits=(1u<<i)|(1u<<(i+5));out&=~bits;
  if((s->valid&dep[i])==dep[i]) out|=(node(s,i)<<i)|(1u<<(i+5));
 }
 return out;
}
static unsigned changes(const State *a,const State *b) {
 unsigned d=a->valid^b->valid;
 for(unsigned i=0;i<F;i++) if(a->v[i]!=b->v[i])d|=1u<<i;
 return d;
}
static uint32_t seed=981203;
static unsigned rnd(void){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed;}
static State seq[4096];
static unsigned ds[4096],expected[4096];
static volatile uint64_t sink;
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+t.tv_nsec*1e-9;}
static int cmp(const void *a,const void *b){double x=*(const double*)a,y=*(const double*)b;return (x>y)-(x<y);}
int main(void){
 for(unsigned scenario=0;scenario<3;scenario++){
  memset(seq,0,sizeof seq);seq[0].valid=127;
  unsigned touched=0;
  for(unsigned j=1;j<4096;j++){
   seq[j]=seq[j-1];unsigned count=scenario==0?1:scenario==1?2:7;
   for(unsigned k=0;k<count;k++){
    unsigned f=scenario==0?CUR:rnd()%F;
    seq[j].v[f]=f<=CUR?rnd()%12:f<=NEG?rnd()%512:rnd()%4;
    if((j%37)==0)seq[j].valid^=1u<<f;
   }
  }
  for(unsigned j=0;j<4096;j++){
   ds[j]=j?changes(&seq[j-1],&seq[j]):127;
   expected[j]=full(&seq[j]);
   for(unsigned i=0;i<5;i++)if(ds[j]&dep[i])touched++;
  }
  unsigned old=0;
  for(unsigned j=0;j<4096;j++){
   old=update(&seq[j],old,ds[j]);
   if(old!=expected[j]){fprintf(stderr,"mismatch %u\n",j);return 1;}
  }
  double times[3][7];
  for(unsigned t=0;t<7;t++)for(unsigned k=0;k<3;k++){
   unsigned mode=(k+t)%3;uint64_t sum=0;double start=now();
   for(unsigned rep=0;rep<256;rep++){
    unsigned prev=0;
    for(unsigned j=0;j<4096;j++){
     if(mode==0)prev=full(&seq[j]);
     else if(mode==1)prev=update(&seq[j],prev,ds[j]);
     else prev=update(&seq[j],prev,j?changes(&seq[j-1],&seq[j]):127);
     sum+=prev;
    }
   }
   times[mode][t]=(now()-start)*1e9/(256.0*4096);sink=sum;
  }
  for(unsigned m=0;m<3;m++)qsort(times[m],7,sizeof(double),cmp);
  printf("%s checks=4096 nodes_touched=%u/20480 full_ns=%.2f dirty_precomputed_ns=%.2f dirty_including_diff_ns=%.2f\n",
   scenario==0?"single_field":scenario==1?"two_fields":"all_fields",touched,times[0][3],times[1][3],times[2][3]);
 }
 return 0;
}
