"""GLX/Gallium end-to-end rendering gate. No assumed renderer strings."""
import ctypes as C
import sys,time
I,U,F,P,S=C.c_int,C.c_uint,C.c_float,C.c_void_p,C.c_char_p
gl=C.CDLL('libGL.so.1')
x=C.CDLL('libX11.so.6')
def fn(name,ret,*args):
    f=getattr(x if name.startswith('X') else gl,name)
    f.restype=ret;f.argtypes=args
    return f
def require(test,detail):
    if not test:raise RuntimeError(detail)
def gala_programs():
    from gi.repository import Gio
    from pathlib import Path
    for name in ('box-blur.frag','rounded-corners.frag'):
        body=Gio.resources_lookup_data('/io/elementary/desktop/gala/shaders/'+name,0).get_data()
        require(body==Path('/run/one-elementary',name).read_bytes(),'Gala overlay '+name)
        program=fn('glCreateProgram',U)()
        for kind,source in ((0x8b31,b'void main(){gl_Position=gl_Vertex;gl_TexCoord[0]=gl_MultiTexCoord0;gl_FrontColor=gl_Color;}'),
                            (0x8b30,b'#define cogl_tex_coord0_in gl_TexCoord[0]\n#define cogl_color_in gl_Color\n#define cogl_color_out gl_FragColor\n'+body)):
            shader=fn('glCreateShader',U,U)(kind)
            src=S(b'#version 110\n'+source)
            fn('glShaderSource',None,U,I,P,P)(shader,1,C.byref(src),None)
            fn('glCompileShader',None,U)(shader)
            status=I()
            fn('glGetShaderiv',None,U,U,P)(shader,0x8b81,C.byref(status))
            if not status.value:
                log=C.create_string_buffer(400)
                fn('glGetShaderInfoLog',None,U,I,P,P)(shader,len(log),None,log)
                raise RuntimeError(name+': '+log.value.decode(errors='replace'))
            fn('glAttachShader',None,U,U)(program,shader)
            fn('glDeleteShader',None,U)(shader)
        fn('glLinkProgram',None,U)(program)
        fn('glGetProgramiv',None,U,U,P)(program,0x8b82,C.byref(status))
        require(status.value,name+' shader link')
        fn('glDeleteProgram',None,U)(program)
def pixels():
    d=fn('XOpenDisplay',P,S)(None)
    require(d,'X display')
    W=C.c_ulong
    root=fn('XDefaultRootWindow',W,P)(d)
    visual=fn('XDefaultVisual',P,P,I)(d,0)
    vid=fn('XVisualIDFromVisual',W,P)(visual)
    class Info(C.Structure):
        _fields_=[('visual',P),('visualid',W),('screen',I),('depth',I),('cl',I),('r',W),('g',W),('b',W),('cs',I),('bp',I)]
    spec=Info();spec.visualid=vid
    n=I()
    vi=fn('XGetVisualInfo',P,P,C.c_long,P,P)(d,1,C.byref(spec),C.byref(n))
    require(vi,'Default visual')
    surface=fn('XCreateSimpleWindow',W,P,W,I,I,U,U,U,W,W)(d,root,0,0,32,32,0,0,0)
    fn('XMapWindow',I,P,W)(d,surface)
    fn('XSync',I,P,I)(d,0)
    ctx=fn('glXCreateContext',P,P,P,P,I)(d,vi,None,1)
    require(surface and ctx and fn('glXMakeContextCurrent',I,P,C.c_ulong,C.c_ulong,P)(d,surface,surface,ctx),'GLX context')
    require(fn('glXIsDirect',I,P,P)(d,ctx),'indirect GLX')
    gala_programs()
    renderer=fn('glGetString',S,U)(0x1f01).decode()
    program=fn('glCreateProgram',U)()
    for kind,body in ((0x8b31,b'void main(){gl_Position=gl_Vertex;}'),(0x8b30,b'void main(){gl_FragColor=vec4(0.,1.,0.,1.);}')):
        shader=fn('glCreateShader',U,U)(kind)
        src=S(b'#version 120\n'+body)
        fn('glShaderSource',None,U,I,P,P)(shader,1,C.byref(src),None)
        fn('glCompileShader',None,U)(shader)
        status=I()
        fn('glGetShaderiv',None,U,U,P)(shader,0x8b81,C.byref(status))
        require(status.value,'shader compilation')
        fn('glAttachShader',None,U,U)(program,shader)
    fn('glLinkProgram',None,U)(program)
    fn('glGetProgramiv',None,U,U,P)(program,0x8b82,C.byref(status))
    require(status.value,'shader link')
    fn('glUseProgram',None,U)(program)
    fn('glViewport',None,I,I,I,I)(0,0,32,32)
    fn('glClearColor',None,F,F,F,F)(1,0,1,1)
    fn('glClear',None,U)(0x4000)
    fn('glBegin',None,U)(4)
    for vx,vy in [(-1,-1),(1,-1),(-1,1)]:fn('glVertex2f',None,F,F)(vx,vy)
    fn('glEnd',None)()
    for pos,rgb in [(4,b'\0\xff\0'),(26,b'\xff\0\xff')]:
        p=(C.c_ubyte*4)()
        fn('glReadPixels',None,I,I,I,I,U,U,P)(pos,pos,1,1,0x1908,0x1401,p)
        require(not fn('glGetError',U)() and bytes(p)[:3]==rgb,'wrong pixel '+str(list(p)))
    fn('glXSwapBuffers',None,P,W)(d,surface)
    fn('glFinish',None)()
    fn('XSync',I,P,I)(d,0)
    image=fn('XGetImage',P,P,W,I,I,U,U,W,I)
    get=fn('XGetPixel',W,P,I,I)
    destroy=fn('XDestroyImage',I,P)
    # Kopper can deliver a swap on a different X connection after XSync.
    deadline=time.monotonic()+2 if 'zink' in renderer.lower() else 0
    while True:
        img=image(d,surface,0,0,32,32,0xffffff,2)
        require(img,'X image')
        try:
            actual=(get(img,4,27)&0xffffff,get(img,26,5)&0xffffff)
        finally:
            destroy(img)
        if actual==(0x00ff00,0xff00ff):break
        require(time.monotonic()<deadline,'X11 presentation '+str(tuple(map(hex,actual))))
        time.sleep(.008)
    print('OE_RENDER '+renderer,flush=True)
if __name__=='__main__':pixels()
