#ifndef X520_PULSE_H
#define X520_PULSE_H
#include <stdint.h>
static inline int fe_ink(const uint32_t *pixels) {
    // Reject blank content, ignoring the opaque alpha channel and the screen edges.
    int n = 0;
    for (int y=120; y<1320; y+=24)
        for (int x=160; x<2144; x+=24)
            if ((pixels[y*2304+x]&0x00ffffff) && ++n>=24) return 1;
    return 0;
}
static inline int fe_valid(int w,int h,int stride,int format) {
    return w==2304 && h==1440 && stride>=w && format==5;
}
#endif
