#pragma once
#include <string.h>

// The SM-X520's 1fb017b glibc ICD reports ARIEL. Earlier probes saw TITAN.
// These strings are secondary evidence after SGPU and Vulkan verification.
static int x540_label(const char *s) {
    return s && !strcasestr(s,"llvmpipe") && !strcasestr(s,"lavapipe") &&
           !strcasestr(s,"softpipe") && !strcasestr(s,"software") &&
           !strcasestr(s,"swiftshader") &&
           (strcasestr(s,"RADV ARIEL") || strcasestr(s,"RADV TITAN") ||
            (strcasestr(s,"Xclipse") && strstr(s,"540")));
}

static inline int zink_radv(const char *r) {
    return x540_label(r) && strcasestr(r,"zink") && strcasestr(r,"radv");
}
