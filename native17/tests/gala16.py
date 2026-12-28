"""Reproduce the 0.14 issue on desktop Mesa using the original ARM64 GResource bytes."""
from pathlib import Path
import ast,ctypes as C,os,subprocess as sp,tempfile
os.environ.update(EGL_PLATFORM='surfaceless',LIBGL_ALWAYS_SOFTWARE='1')
P,I,S=C.c_void_p,C.c_int,C.c_char_p
egl=C.CDLL('libEGL.so.1')
gl=C.CDLL('libGL.so.1')
def fn(name,ret,*args):
    f=getattr(egl if name.startswith('egl') else gl,name)
    f.restype=ret
    f.argtypes=args
    return f
d=fn('eglGetDisplay',P,P)(None)
assert d and fn('eglInitialize',I,P,P,P)(d,None,None)
assert fn('eglBindAPI',I,I)(0x30a2)
ctx=fn('eglCreateContext',P,P,P,P,P)(d,None,None,None)
assert ctx and fn('eglMakeCurrent',I,P,P,P,P)(d,None,None,ctx)
print(fn('glGetString',S,I)(0x1f01))
def shader(src):
    handle=fn('glCreateShader',I,I)(0x8b30)
    text=S(b'#version 110\n#define cogl_tex_coord0_in gl_TexCoord[0]\n#define cogl_color_in gl_Color\n#define cogl_color_out gl_FragColor\n'+src)
    fn('glShaderSource',None,I,I,P,P)(handle,1,C.byref(text),None)
    fn('glCompileShader',None,I)(handle)
    status=I()
    fn('glGetShaderiv',None,I,I,P)(handle,0x8b81,C.byref(status))
    log=C.create_string_buffer(1500)
    fn('glGetShaderInfoLog',None,I,I,P,P)(handle,len(log),None,log)
    return status.value,log.value.decode()
for n in ('box-blur.frag','rounded-corners.frag'):
    orig=sp.check_output(['gresource','extract','out/fs/usr/lib/aarch64-linux-gnu/libgala.so.0','/io/elementary/desktop/gala/shaders/'+n])
    ok,log=shader(orig)
    print(n,'original',log.strip()[:360])
    assert not ok and ('implicitly convert' in log or 'initializer of type int' in log)
    ok,log=shader(Path('stage/linux',n).read_bytes())
    assert ok,log
    print('PASS corrected',n,'GLSL 110')
with tempfile.TemporaryDirectory() as w:
    run=Path(w)
    node=next(x for x in ast.walk(ast.parse(Path('stage/linux/fe-session.py').read_text())) if isinstance(x,ast.FunctionDef) and x.name=='request')
    exec(compile(ast.Module(body=[node],type_ignores=[]),'stop','exec'))
    request()
    flag=run/'stop'
    assert flag.stat().st_mode&0o777==0o600
    flag.write_text('existing')
    flag.chmod(0o400)
    old=flag.stat().st_mtime_ns
    request()
    assert flag.stat().st_mtime_ns==old and flag.read_text()=='existing'
    flag.rename(run/'target')
    flag.symlink_to(run/'target')
    request()
    assert flag.stat().st_mtime_ns==old
    print('PASS idempotent stop, protected flag and symlink unchanged')
    script=Path('app-linux/app/src/main/assets/root/oneos_linux_root.sh').read_text()
    case=script.split('gpu-choice)',1)[1].split(';;',1)[0]
    bb=run/'busybox'
    bb.write_text('#!/bin/sh\nexec "$@"\n')
    bb.chmod(0o700)
    log=run/'session-inner.log'
    log.write_bytes(b'noise\x00\nOE_GPU testing software\nX520 GLX OK\nsecret unrelated\n')
    report=sp.check_output(['/bin/sh','-c',case],env=dict(os.environ,BB=str(bb),LOGDIR=w))
    assert report==b'OE_GPU testing software\nX520 GLX OK\n',report
    print('PASS GPU log reads renderer evidence and excludes unrelated lines')
