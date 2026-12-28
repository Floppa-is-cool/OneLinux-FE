#include "pulse.h"
#include <assert.h>
#include <stdio.h>
static uint32_t frame[2304*1440];
int main(void){
 assert(fe_valid(2304,1440,2304,5));
 assert(!fe_valid(2112,1320,2112,5));
 assert(!fe_valid(2304,1440,2303,5));
 assert(!fe_valid(2304,1440,2304,1));
 for(int i=0;i<2304*1440;i++)frame[i]=0xff000000;
 assert(!fe_ink(frame));
 for(int i=0;i<200*2304;i++)frame[500*2304+i]=0xffffffff;
 assert(fe_ink(frame));
 puts("PASS X520 format, stride, blank and visible content checks");
}
