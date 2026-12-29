static int zink_radv(const char *r) {
    return r && strcasestr(r,"zink") && strcasestr(r,"radv") &&
        (strcasestr(r,"titan") || (strcasestr(r,"xclipse") && strstr(r,"540"))) &&
        !strcasestr(r,"llvmpipe") && !strcasestr(r,"lavapipe") && !strcasestr(r,"software");
}
