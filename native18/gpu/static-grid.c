// SPDX-License-Identifier: Apache-2.0
// Manual, bounded X11 pattern. No GL, input grab or desktop selection.
#include <X11/Xlib.h>
#include <stdio.h>
#include <unistd.h>
#include <string.h>

int main(int argc, char **argv)
{
    if (getuid() == 0 || argc != 2 || strcmp(argv[1], "--show-30s")) {
        fprintf(stderr, "Run static-grid --show-30s as the guest desktop user\n");
        return 2;
    }
    Display *d = XOpenDisplay(NULL);
    if (!d) return 3;
    int s = DefaultScreen(d);
    Visual *v = DefaultVisual(d, s);
    if (DisplayWidth(d,s)!=2304 || DisplayHeight(d,s)!=1440 || DefaultDepth(d,s)!=24 ||
        v->class!=TrueColor || v->red_mask!=0xff0000 || v->green_mask!=0xff00 || v->blue_mask!=0xff) {
        fprintf(stderr, "Requires native18 2304x1440 TrueColor depth 24\n");
        XCloseDisplay(d);
        return 4;
    }
    Window root = RootWindow(d,s);
    Pixmap grid = XCreatePixmap(d,root,2304,1440,24);
    GC gc = XCreateGC(d,grid,0,NULL);
    for (unsigned y=0;y<6;++y) for (unsigned x=0;x<8;++x) {
        unsigned rgb=((32+28*x)<<16) | ((32+36*y)<<8) | ((x+y)%2 ? 208 : 48);
        XSetForeground(d,gc,rgb);
        XFillRectangle(d,grid,gc,x*288,y*240,288,240);
    }
    XSetWindowAttributes attr={.override_redirect=True,.background_pixmap=grid};
    Window win=XCreateWindow(d,root,0,0,2304,1440,0,24,InputOutput,v,
                             CWOverrideRedirect|CWBackPixmap,&attr);
    XMapRaised(d,win);
    XSync(d,False);
    puts("Grid mapped for 30 seconds");
    fflush(stdout);
    sleep(30);
    XCloseDisplay(d);
    return 0;
}
