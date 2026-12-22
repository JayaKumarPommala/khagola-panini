#define _GNU_SOURCE
#define main batch_program_main
#include "batch.c"
#undef main
#include <linux/perf_event.h>
#include <sys/syscall.h>
#include <sys/ioctl.h>
#include <unistd.h>
#include <errno.h>
int main(void) {
 struct {const char *name; unsigned type; uint64_t config;} events[]={
  {"instructions",PERF_TYPE_HARDWARE,PERF_COUNT_HW_INSTRUCTIONS},
  {"branch-misses",PERF_TYPE_HARDWARE,PERF_COUNT_HW_BRANCH_MISSES},
  {"L1-dcache-load-misses",PERF_TYPE_HW_CACHE,PERF_COUNT_HW_CACHE_L1D |
    ((uint64_t)PERF_COUNT_HW_CACHE_OP_READ<<8) | ((uint64_t)PERF_COUNT_HW_CACHE_RESULT_MISS<<16)}};
 for(unsigned e=0;e<3;e++){
  struct perf_event_attr a={0};a.type=events[e].type;a.size=sizeof a;a.config=events[e].config;
  a.disabled=1;a.exclude_kernel=1;a.exclude_hv=1;
  int fd=(int)syscall(SYS_perf_event_open,&a,0,-1,-1,0);
  if(fd<0){printf("%s unavailable: %s\n",events[e].name,strerror(errno));continue;}
  Planes p; uint64_t count=0;
  for(unsigned g=0;g<G;g++)for(unsigned l=0;l<64;l++)for(unsigned f=0;f<F;f++)data[g][l].v[f]=rnd()&511;
  ioctl(fd,PERF_EVENT_IOC_RESET,0);ioctl(fd,PERF_EVENT_IOC_ENABLE,0);
  for(unsigned r=0;r<REPS;r++)for(unsigned g=0;g<G;g++){pack(&p,data[g],64);sink=p.p[BODY][0];}
  ioctl(fd,PERF_EVENT_IOC_DISABLE,0);
  if(read(fd,&count,sizeof count)==sizeof count)
   printf("%s %llu per_64_batch %.2f\n",events[e].name,(unsigned long long)count,(double)count/(REPS*G));
  close(fd);
 }
 return 0;
}
