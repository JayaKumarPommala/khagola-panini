#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <stdio.h>
#include <time.h>
#include <stdlib.h>
#define NO __attribute__((noipa))
static const uint32_t masks[2]={48,453};
static uint32_t b[1024],s[1024],ids[1024],seed=9812;
static volatile uint64_t sink;
static uint32_t rnd(void){seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed;}
static NO unsigned direct(uint32_t x,uint32_t y) {
 return ((x&453u)!=0)&&((y&453u)!=0);
}
static NO unsigned indirect(uint32_t x,uint32_t y,uint32_t id) {
 uint32_t m=masks[id];return ((x&m)!=0)&&((y&m)!=0);
}
static double now(void){struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+t.tv_nsec*1e-9;}
static int cmp(const void *a,const void *b){double x=*(const double*)a,y=*(const double*)b;return (x>y)-(x<y);}
int main(void) {
 unsigned checks=0;
 for(unsigned x=0;x<512;x++)for(unsigned y=0;y<512;y++){
  if(direct(x,y)!=indirect(x,y,1))return 1;
  checks++;
 }
 for(unsigned i=0;i<1024;i++){b[i]=rnd()&511;s[i]=rnd()&511;ids[i]=1;}
 double ts[2][7];uint64_t expected=0;
 for(unsigned t=0;t<7;t++)for(unsigned k=0;k<2;k++){
  unsigned m=(k+t)%2;uint64_t sum=0;double start=now();
  for(unsigned r=0;r<5000;r++)for(unsigned i=0;i<1024;i++)
   sum+=m?indirect(b[i],s[i],ids[i]):direct(b[i],s[i]);
  double end=now();sink=sum;
  if(t==0&&k==0)expected=sum;
  if(sum!=expected)return 1;
  ts[m][t]=(end-start)*1e9/5120000.0;
 }
 for(unsigned m=0;m<2;m++)qsort(ts[m],7,sizeof(double),cmp);
 printf("checks %u direct_ns %.4f table_ns %.4f checksum %llu\n",checks,ts[0][3],ts[1][3],(unsigned long long)expected);
}
