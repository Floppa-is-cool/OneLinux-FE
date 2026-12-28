// Fixed argv for the Termux Android EGL backend. Never execute the renderer as root.
#define _GNU_SOURCE
#include <unistd.h>
#include <grp.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/prctl.h>
#include <sys/stat.h>
#include <limits.h>
#include <errno.h>
static void fail(const char *msg) { perror(msg); _exit(70); }
int main(int argc,char **argv){
    if(argc!=2 || strncmp(argv[1],"/data/app/",10) || strstr(argv[1],".."))return 64;
    pid_t parent=getppid();
    int guest=geteuid()==0;
    umask(077);
    if(prctl(PR_SET_NO_NEW_PRIVS,1,0,0,0))fail("no-new-privs");
    if(guest){
        // Already inside the session's 0700 XDG_RUNTIME_DIR, before the chroot.
        struct stat st;
        if(stat(".",&st) || st.st_uid!=12000 || (st.st_mode&0777)!=0700)return 65;
        if(prctl(PR_SET_KEEPCAPS,0,0,0,0) || setgroups(0,NULL) ||
           setresgid(12000,12000,12000) || setresuid(12000,12000,12000))fail("drop identity");
        if(getuid()!=12000 || geteuid()!=12000 || getgid()!=12000 || getgroups(0,NULL)!=0)return 66;
    }
    if(getuid()<10000 || getuid()!=geteuid())return 67;
    if(prctl(PR_SET_PDEATHSIG,SIGKILL,0,0,0) || parent<=1 || getppid()!=parent)return 68;
    char server[PATH_MAX];
    if(snprintf(server,sizeof server,"%s/liboevtest.so",argv[1])>=(int)sizeof server)return 69;
    if(clearenv() || setenv("LD_LIBRARY_PATH",argv[1],1) || setenv("TMPDIR",".",1) ||
       setenv("PATH","/system/bin",1) || setenv("HOME",".",1))fail("environment");
    // Upstream selects Android EGL/GLES by argv[0]. The desktop needs concurrent clients.
    if(guest)execl(server,"virgl_test_server_android","--socket-path","./virgl",(char*)0);
    else execl(server,"virgl_test_server_android","--socket-path","./virgl","--no-loop-or-fork",(char*)0);
    fail("exec renderer");
}
