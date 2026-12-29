// Host-only QEMU fixture. Report a character device for one empty test file.
// No ioctl is simulated. Never included in the tablet package.
#define _GNU_SOURCE
#include <dlfcn.h>
#include <string.h>
#include <sys/stat.h>
#include <sys/sysmacros.h>

static int fixture(int rc,const char *path,struct stat64 *buf) {
    if (!rc && !strcmp(path,"/dev/dri/renderD128")) {
        buf->st_mode=S_IFCHR|0600;
        buf->st_rdev=makedev(226,128);
    }
    return rc;
}
int __xstat64(int ver, const char *path, struct stat64 *buf) {
    int (*real)(int,const char *,struct stat64 *)=dlsym(RTLD_NEXT,"__xstat64");
    return fixture(real(ver,path,buf),path,buf);
}
int stat64(const char *path, struct stat64 *buf) {
    int (*real)(const char *,struct stat64 *)=dlsym(RTLD_NEXT,"stat64");
    return fixture(real(path,buf),path,buf);
}
