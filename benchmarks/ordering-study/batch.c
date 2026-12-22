#define _POSIX_C_SOURCE 200809L
#include <stdint.h>
#include <stdio.h>
#include <string.h>
#include <time.h>
#include <stdlib.h>
enum { F=7, G=128, REPS=150, T=5 };
/* Representative pure kernel predicates, with canonical source field semantics. */
enum { PREV,CUR,BODY,SOUL,NEG,REL,NAT };
typedef struct { uint16_t v[F]; } State;
typedef struct { uint64_t p[F][9]; } Planes;
static State data[G][64];
static Planes prepared[G];
static uint64_t output[G][5];
static volatile uint64_t sink;
static uint32_t seed=10872;
static uint32_t rnd(void) { seed^=seed<<13;seed^=seed>>17;seed^=seed<<5;return seed; }
#define NO __attribute__((noipa))
static NO unsigned scalar(const State *s) {
 unsigned p=s->v[PREV],c=s->v[CUR],b=s->v[BODY],a=s->v[SOUL],n=s->v[NEG];
 unsigned r=s->v[REL],t=s->v[NAT];
 unsigned frog=(p==5&&c==3)||(p==4&&c==2)||(p==2&&c==4)||(p==3&&c==5);
 unsigned lion=(p==11&&c==7)||(p==7&&c==11)||(p==8&&c==0)||(p==0&&c==8);
 return frog|(lion<<1)|(((b&n)!=0&&(a&n)!=0)<<2)|((r==2&&t==2)<<3)|((r==0&&t==1)<<4);
}
static NO void pack(Planes *p,const State *s,unsigned B) {
 memset(p,0,sizeof *p);
 for(unsigned f=0;f<F;f++) for(unsigned b=0;b<9;b++) {
  uint64_t z=0;
  for(unsigned l=0;l<B;l++) z|=(uint64_t)((s[l].v[f]>>b)&1)<<l;
  p->p[f][b]=z;
 }
}
static inline uint64_t eq(const Planes *p,unsigned f,unsigned v) {
 uint64_t z=UINT64_MAX;
 for(unsigned b=0;b<9;b++) z &= (v>>b)&1 ? p->p[f][b] : ~p->p[f][b];
 return z;
}
static NO void evaluate(const Planes *p,uint64_t *o) {
 #define E(f,v) eq(p,f,v)
 o[0]=(E(PREV,5)&E(CUR,3))|(E(PREV,4)&E(CUR,2))|(E(PREV,2)&E(CUR,4))|(E(PREV,3)&E(CUR,5));
 o[1]=(E(PREV,11)&E(CUR,7))|(E(PREV,7)&E(CUR,11))|(E(PREV,8)&E(CUR,0))|(E(PREV,0)&E(CUR,8));
 uint64_t b=0,s=0;
 for(unsigned j=0;j<9;j++) {
  b|=p->p[BODY][j]&p->p[NEG][j]; s|=p->p[SOUL][j]&p->p[NEG][j];
 }
 o[2]=b&s; o[3]=E(REL,2)&E(NAT,2); o[4]=E(REL,0)&E(NAT,1);
 #undef E
}
static NO void scatter(const uint64_t *o,uint8_t *dst,unsigned B) {
 for(unsigned l=0;l<B;l++) {
  unsigned z=0; for(unsigned q=0;q<5;q++) z|=(unsigned)((o[q]>>l)&1)<<q;
  dst[l]=(uint8_t)z;
 }
}
static const unsigned deps[F]={3,3,4,4,4,24,24};
static NO unsigned dirty(unsigned field) { return deps[field]; }
static NO uint64_t scalar_batch(unsigned g,unsigned B) {
 uint64_t sum=0; for(unsigned l=0;l<B;l++) sum+=scalar(&data[g][l]); return sum;
}
static NO uint64_t run_phase(unsigned phase,unsigned g,unsigned B) {
 Planes p; uint64_t o[5]; uint8_t out[64]; uint64_t sum=0;
 switch(phase) {
 case 0: pack(&p,data[g],B); return p.p[BODY][0]; /* pack only */
 case 1: evaluate(&prepared[g],o); return o[2]^o[0]; /* eval only */
 case 2: for(unsigned l=0;l<B;l++) sum+=dirty((g+l)%F); return sum;
 case 3: scatter(output[g],out,B); for(unsigned l=0;l<B;l++) sum+=out[l];
         return sum;
 case 4: pack(&p,data[g],B); evaluate(&p,o); scatter(o,out,B);
         for(unsigned l=0;l<B;l++) sum+=out[l];
         return sum;
 default: return scalar_batch(g,B);
 }
}
static double now(void) { struct timespec t;clock_gettime(CLOCK_MONOTONIC,&t);return t.tv_sec+t.tv_nsec*1e-9; }
static int cmp(const void *a,const void *b) { double x=*(const double*)a,y=*(const double*)b;return (x>y)-(x<y); }
int main(void) {
 for(unsigned g=0;g<G;g++) for(unsigned l=0;l<64;l++) {
  State *s=&data[g][l]; s->v[PREV]=rnd()%12;s->v[CUR]=rnd()%12;
  for(unsigned f=BODY;f<=NEG;f++)s->v[f]=rnd()%512;
  s->v[REL]=rnd()%4;s->v[NAT]=rnd()%4;
 }
 unsigned checks=0;
 for(unsigned g=0;g<G;g++) {
  pack(&prepared[g],data[g],64);evaluate(&prepared[g],output[g]);
  for(unsigned b=1;b<=64;b*=2) {
   Planes p;uint64_t o[5];uint8_t out[64];
   pack(&p,data[g],b);evaluate(&p,o);scatter(o,out,b);
   for(unsigned l=0;l<b;l++) {if(out[l]!=scalar(&data[g][l]))return 1;checks++;}
  }
 }
 fprintf(stderr,"PASS %u lane comparisons\n",checks);
 const char *names[]={"pack","evaluate","dirty","scatter","packed_total","scalar"};
 puts("B,phase,median_ns_per_request");
 for(unsigned B=1;B<=64;B*=2) {
  double ts[6][T];
  for(unsigned t=0;t<T;t++) for(unsigned k=0;k<6;k++) {
   unsigned phase=(k+t)%6;uint64_t sum=0;double a=now();
   for(unsigned rep=0;rep<REPS;rep++) for(unsigned g=0;g<G;g++)
     sum+=run_phase(phase,g,B);
   double z=now();sink=sum;ts[phase][t]=(z-a)*1e9/(REPS*(double)G*B);
  }
  for(unsigned p=0;p<6;p++) {qsort(ts[p],T,sizeof(double),cmp);printf("%u,%s,%.3f\n",B,names[p],ts[p][T/2]);}
 }
}
