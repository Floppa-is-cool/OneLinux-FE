// SPDX-License-Identifier: MIT
// Build-host test for GLX_EXT_texture_from_pixmap and odd/full width swaps.
#include <GL/glx.h>
#include <X11/Xutil.h>
#include <stdio.h>
#include <string.h>
#include <stdint.h>
#include <stdlib.h>
#define CHECK(x) do { if (!(x)) { fprintf(stderr,"FAIL pixmap line %d %s\n",__LINE__,#x); exit(1); } } while(0)

static void swap(Display *d,Window win,int width,int height) {
    glViewport(0,0,width,height);
    glClearColor(0,0,1,1);
    glClear(GL_COLOR_BUFFER_BIT);
    glEnable(GL_SCISSOR_TEST);
    glScissor(0,height-17,width-5,17);
    glClearColor(1,0,0,1);
    glClear(GL_COLOR_BUFFER_BIT);
    glDisable(GL_SCISSOR_TEST);
    glXSwapBuffers(d,win);
    glFinish();
    CHECK(glGetError()==GL_NO_ERROR);
    XSync(d,False);
    XImage *im=XGetImage(d,win,0,0,width,height,AllPlanes,ZPixmap);
    CHECK(im);
    for(int y=0;y<height;y++)for(int x=0;x<width;x++)
        CHECK((XGetPixel(im,x,y)&0xffffff)==(y<17 && x<width-5?0xff0000:0xff));
    XDestroyImage(im);
    printf("PASS GLX swap %dx%d all pixels\n",width,height);
}

int main(void) {
    setbuf(stdout,NULL);
    Display *d=XOpenDisplay(NULL);
    CHECK(d && DefaultDepth(d,0)==24);
    CHECK(strstr(glXQueryExtensionsString(d,0),"GLX_EXT_texture_from_pixmap"));
    Window root=DefaultRootWindow(d);
    enum { W=257,H=113 };
    Window win=XCreateSimpleWindow(d,root,32,14,W,H,0,0,0);
    XMapWindow(d,win);
    XSync(d,False);
    XVisualInfo spec={.visualid=XVisualIDFromVisual(DefaultVisual(d,0))};
    int n;
    XVisualInfo *v=XGetVisualInfo(d,VisualIDMask,&spec,&n);
    CHECK(v && n==1);
    GLXContext ctx=glXCreateContext(d,v,NULL,True);
    CHECK(ctx && glXMakeCurrent(d,win,ctx) && glXIsDirect(d,ctx));
    CHECK(strstr((const char *)glGetString(GL_RENDERER),"zink"));
    swap(d,win,W,H);

    const int cfg[]={GLX_DRAWABLE_TYPE,GLX_PIXMAP_BIT,GLX_BIND_TO_TEXTURE_RGB_EXT,True,
                     GLX_RENDER_TYPE,GLX_RGBA_BIT,GLX_ALPHA_SIZE,0,None};
    GLXFBConfig *fb=glXChooseFBConfig(d,0,cfg,&n);
    CHECK(fb && n);
    GLXFBConfig choice=NULL;
    for(int i=0;i<n;i++){
        XVisualInfo *info=glXGetVisualFromFBConfig(d,fb[i]);
        int targets=0,samples=0;
        glXGetFBConfigAttrib(d,fb[i],GLX_BIND_TO_TEXTURE_TARGETS_EXT,&targets);
        glXGetFBConfigAttrib(d,fb[i],GLX_SAMPLES,&samples);
        if(info && info->depth==24 && !samples && (targets & GLX_TEXTURE_2D_BIT_EXT))
            choice=fb[i];
        if(info)XFree(info);
        if(choice)break;
    }
    CHECK(choice);
    Pixmap pm=XCreatePixmap(d,root,W,H,24);
    GC gc=XCreateGC(d,pm,0,NULL);
    int attrs[]={GLX_TEXTURE_TARGET_EXT,GLX_TEXTURE_2D_EXT,GLX_TEXTURE_FORMAT_EXT,GLX_TEXTURE_FORMAT_RGB_EXT,None};
    GLXPixmap gp=glXCreatePixmap(d,choice,pm,attrs);
    CHECK(gp);
    PFNGLXBINDTEXIMAGEEXTPROC bindtex=(PFNGLXBINDTEXIMAGEEXTPROC)glXGetProcAddress((const GLubyte*)"glXBindTexImageEXT");
    PFNGLXRELEASETEXIMAGEEXTPROC release=(PFNGLXRELEASETEXIMAGEEXTPROC)glXGetProcAddress((const GLubyte*)"glXReleaseTexImageEXT");
    CHECK(bindtex && release);
    GLuint tex;
    glGenTextures(1,&tex);
    glBindTexture(GL_TEXTURE_2D,tex);
    for(int pass=0;pass<2;pass++){
       XSetForeground(d,gc,0x0000ff);
       XFillRectangle(d,pm,gc,0,0,W,H);
       XSetForeground(d,gc,0x00ff00);
       int split=19+pass*71;
       XFillRectangle(d,pm,gc,0,0,split,H);
       XSync(d,False);
       bindtex(d,gp,GLX_FRONT_LEFT_EXT,NULL);
       GLint w,h;
       glGetTexLevelParameteriv(GL_TEXTURE_2D,0,GL_TEXTURE_WIDTH,&w);
       glGetTexLevelParameteriv(GL_TEXTURE_2D,0,GL_TEXTURE_HEIGHT,&h);
       CHECK(w==W && h==H);
       unsigned char data[H][W][4];
       glGetTexImage(GL_TEXTURE_2D,0,GL_RGBA,GL_UNSIGNED_BYTE,data);
       CHECK(glGetError()==GL_NO_ERROR);
       for(int y=0;y<H;y++)for(int x=0;x<W;x++){
           unsigned char *p=data[y][x];
           CHECK(!p[0] && p[1]==(x<split?255:0) && p[2]==(x<split?0:255));
       }
       release(d,gp,GLX_FRONT_LEFT_EXT);
       printf("PASS texture from X pixmap %dx%d update=%d\n",W,H,pass);
    }
    glDeleteTextures(1,&tex);
    glXDestroyPixmap(d,gp);
    XFreeGC(d,gc);
    XFreePixmap(d,pm);
    XMoveResizeWindow(d,win,0,0,2304,1440);
    XSync(d,False);
    glXMakeCurrent(d,None,NULL);
    CHECK(glXMakeCurrent(d,win,ctx));
    swap(d,win,2304,1440);
    glXMakeCurrent(d,None,NULL);
    glXDestroyContext(d,ctx);
    XDestroyWindow(d,win);
    XCloseDisplay(d);
    return 0;
}
