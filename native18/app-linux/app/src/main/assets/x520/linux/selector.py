"""X520 render selection after Xvfb starts, before starting Gala. Only unprivileged execution."""
import os,re,sys,subprocess as sp
from pathlib import Path
def verified(value):
    name=value.lower()
    return (name.startswith('virgl (') and name.endswith(')') and
            bool(re.search(r'\bxclipse\s+540\b',name)) and
            not any(x in name for x in ('llvm','swiftshader','softpipe','swrast','software','lavapipe','mali','adreno')))
def trial(env):
    data=sp.check_output([sys.executable,'-B','/tmp/render_check.py'],env={**os.environ,**env},
                         text=True,timeout=30,stderr=sp.STDOUT)
    if env.get('FE_ZINK_XIMAGE')=='1':
        require_ximage(data,'32x32')
    (label,)= [x[10:] for x in data.splitlines() if x.startswith('OE_RENDER ')]
    return label
def choose(run,requested,probe=trial,*,native=None):
    if native is not None:
        from native_x540 import candidate, RENDERER
        try:
            env=candidate(native)
        except (ValueError,OSError,sp.SubprocessError) as err:
            print('Native RadeonSI unavailable:',str(err)[:180],flush=True)
        else:
            # Never follow a hung GPU trial with another hardware probe.
            name=probe(env)
            if name.startswith(RENDERER):
                return env,name
            print('Rejected native renderer:',name[:180],flush=True)
            requested=False
    base=dict(LIBGL_ALWAYS_SOFTWARE='1')
    if requested and (run/'virgl').is_socket():
        try:
            env=dict(base,GALLIUM_DRIVER='virpipe',VTEST_SOCKET_NAME=str(run/'virgl'))
            name=probe(env)
            if verified(name):return env,name
            print('Rejected VirGL renderer:',name[:180],flush=True)
        except (ValueError,OSError,sp.SubprocessError) as err:
            print('VirGL draw or presentation failed:',type(err).__name__,flush=True)
    env=dict(base,GALLIUM_DRIVER='llvmpipe')
    name=probe(env)
    if not name.startswith('llvmpipe ('):raise RuntimeError('No verified software renderer')
    return env,name
def activate(run):
    # libgala uses Gio resources. Override only these two exact names in guest processes.
    os.environ['G_RESOURCE_OVERLAYS']=':'.join(
        '/io/elementary/desktop/gala/shaders/'+n+'=/run/one-elementary/'+n
        for n in ('box-blur.frag','rounded-corners.frag'))
    # Prevent a previous lab environment from leaking into fallback probes.
    for key in ('MESA_LOADER_DRIVER_OVERRIDE','LIBGL_DRIVERS_PATH','GBM_BACKENDS_PATH',
                'GBM_BACKEND','X540_EXPERIMENTAL','GALLIUM_DRIVER','VTEST_SOCKET_NAME',
                'LIBGL_ALWAYS_INDIRECT','MESA_GL_VERSION_OVERRIDE','MESA_GLSL_VERSION_OVERRIDE'):
        os.environ.pop(key,None)
    if os.getenv('FE_GPU')=='3':
        print('OE_GPU RADV + Zink selected',flush=True)
        env,renderer=zink_trial(run)
    else:
        requested=os.getenv('FE_GPU')=='1'
        print('OE_GPU VirGL endpoint available' if requested else ('OE_GPU RadeonSI selected' if os.getenv('FE_GPU')=='2' else 'OE_GPU testing software'),flush=True)
        kit=os.getenv('FE_NATIVE_X540')
        env,renderer=desktop_trial(run) if os.getenv('FE_GPU')=='2' else choose(run,requested,native=Path(kit) if kit else None)
    os.environ.pop('VTEST_SOCKET_NAME',None)
    os.environ.update(env)
    print('OE_GPU GLX Gala resources compiled and linked, pixels passed, selected '+renderer,flush=True)
    line='OpenGL renderer string: '+renderer
    (run/'renderer').write_text(line+'\n')
    print('X520 GLX triangle and X11 pixels verified • '+line,flush=True)

def check_render_node(prefix,node,*,platform=False):
    import ctypes as c
    import stat
    drm=c.CDLL(str(prefix/'lib/libdrm.so.2'),use_errno=True)
    classify=drm.drmGetNodeTypeFromFd
    classify.argtypes=[c.c_int]
    classify.restype=c.c_int
    fd=os.open(node,os.O_RDWR|os.O_CLOEXEC|os.O_NOFOLLOW)
    try:
        st=os.fstat(fd)
        ident=f'{os.major(st.st_rdev)}:{os.minor(st.st_rdev)}'
        if not stat.S_ISCHR(st.st_mode) or ident!='226:128':
            raise RuntimeError('Unexpected SGPU device '+ident)
        meta=Path('/sys/dev/char/226:128/device/drm/renderD128/dev')
        if meta.read_text().strip()!=ident:
            raise RuntimeError('SGPU metadata mismatch')
        c.set_errno(0)
        kind=classify(fd)
        print(f'OE_GPU libdrm {ident} node_type={kind} expected=2 uid={os.getuid()}',flush=True)
        if kind!=2:
            raise RuntimeError(f'libdrm did not identify a render node errno={c.get_errno()}')
        if platform:
            # Only renderD128 is mounted. Request full bus *and* device info,
            # as a count-only call does not parse the OF compatible strings.
            devices=(c.c_void_p*2)()
            drm.drmGetDevices2.argtypes=[c.c_uint,c.POINTER(c.c_void_p),c.c_int]
            drm.drmFreeDevices.argtypes=[c.POINTER(c.c_void_p),c.c_int]
            drm.drmFreeDevices.restype=None
            count=drm.drmGetDevices2(0,devices,len(devices))
            if count>0:drm.drmFreeDevices(devices,count)
            print(f'OE_GPU libdrm drmGetDevices2={count} expected=1',flush=True)
            if count!=1:
                raise RuntimeError('SGPU platform enumeration failed before Vulkan')
    finally:
        os.close(fd)

def evidence(label,output):
    if isinstance(output,bytes):output=output.decode(errors='replace')
    lines=(output or '').splitlines()
    # Do not lose the causal failure if teardown is noisy.
    first=next((i for i,line in enumerate(lines) if 'failed' in line.lower() or line.startswith('FAIL ')),len(lines))
    begin=max(0,first-8) if first<len(lines) else max(0,len(lines)-24)
    for line in lines[begin:begin+24]:
        print('OE_GPU',label,line[:240],flush=True)

def desktop_trial(run, probe=trial, prefix=Path('/opt/x540')):
    """X11 CPU transport, direct SGPU rendering. Stop on the first failure."""
    import hashlib
    from native_x540 import RENDERER
    if os.getuid()==0 or os.getenv('DISPLAY')!=':47':
        raise PermissionError('Private non-root Xvfb required')
    with (run/'x540.started').open('x') as out:
        out.write('one attempt\n')
        out.flush()
        os.fsync(out.fileno())
    manifest=prefix/'SHA256SUMS'
    if hashlib.sha256(manifest.read_bytes()).hexdigest()!='d920216674c3c110ea146e06f37bb9c4d8967519bb04fe319cb700b71669b020':
        raise RuntimeError('RadeonSI manifest mismatch')
    sp.run(['sha256sum','-c','--quiet','SHA256SUMS'],cwd=prefix,check=True,timeout=12)
    env=dict(LD_LIBRARY_PATH=str(prefix/'lib'),LIBGL_DRIVERS_PATH=str(prefix/'lib/dri'),
             GBM_BACKENDS_PATH=str(prefix/'lib/gbm'),GBM_BACKEND='dri',
             MESA_LOADER_DRIVER_OVERRIDE='radeonsi',GALLIUM_DRIVER='radeonsi',
             LIBGL_ALWAYS_SOFTWARE='0',X540_EXPERIMENTAL='1',X540_X11_COPY='1',
             MESA_SHADER_CACHE_DISABLE='true',mesa_glthread='false',GALLIUM_THREAD='0',
             AMD_DEBUG='notiling',LIBGL_KOPPER_DISABLE='1')
    def check(cmd,marker):
        if (run/'stop').exists():raise RuntimeError('Session ended before next GPU operation')
        label=cmd[1] if cmd[0].name=='device' else cmd[0].name
        print('OE_GPU checking',label,flush=True)
        try:
            result=sp.run(cmd,env={**os.environ,**env},stdout=sp.PIPE,stderr=sp.STDOUT,
                          text=True,errors='replace',timeout=25)
        except sp.TimeoutExpired as e:
            evidence(label,e.output)
            raise RuntimeError(label+' timeout. Stop. No retry.')
        if result.returncode or marker not in result.stdout.splitlines():
            evidence(label,result.stdout)
            print('OE_GPU stopped',label,'exit='+str(result.returncode),flush=True)
            raise RuntimeError(f'{label} stopped (exit {result.returncode}). See preceding evidence.')
        print('OE_GPU',marker,flush=True)
    node='/dev/dri/renderD128'
    check([prefix/'bin/device','eligible',node],'ELIGIBILITY failures=0')
    try:check_render_node(prefix,node)
    except OSError as e:
        print('OE_GPU node failure',e,flush=True)
        raise
    check([prefix/'bin/device','buffers',node],'PASS GFX COPY_DATA fence and guarded readback')
    check([prefix/'bin/render',node],'PASS draw 4096 pixels')
    check([prefix/'bin/live'],'PASS live EGL X11 X4FB 16384 pixels')
    if (run/'stop').exists():raise RuntimeError("Stopped before GLX")
    try:name=probe(env)
    except (sp.CalledProcessError,sp.TimeoutExpired) as e:
        evidence('GLX',e.output)
        raise RuntimeError('GLX swap or shader test failed. Stop.')
    if not name.startswith(RENDERER): raise RuntimeError('Unexpected GLX renderer '+name)
    print('OE_GPU Xclipse desktop trial. X11 CPU presentation. No DRI3.',flush=True)
    return env,name

def ximage_environment():
    """Private Zink X11 stack for the live test, GLX and the desktop."""
    return dict(LD_LIBRARY_PATH='/tmp/radv',FE_ZINK_XIMAGE='1',
                LIBGL_KOPPER_DISABLE='true',LIBGL_KOPPER_DRI2='false')

def require_ximage(output,size):
    prefix='OE_GPU Zink XImage '+size+' stride='
    if not any(line.startswith(prefix) for line in output.splitlines()):
        raise RuntimeError('Missing private Zink XImage transfer '+size)

def zink_trial(run, probe=trial):
    """Gate Gala on this session's own SGPU, Vulkan, EGL, X4FB and GLX results."""
    if os.getuid()!=12000 or os.getenv('DISPLAY')!=':47':
        raise PermissionError('Private Xvfb desktop user required')
    (run/'radv.started').touch(exist_ok=False)
    kit=Path('/tmp/radv')
    prefix=Path('/opt/x540')
    node='/dev/dri/renderD128'
    check_render_node(prefix,node,platform=True)
    for key in ('LIBGL_ALWAYS_SOFTWARE','GALLIUM_DRIVER','VK_ICD_FILENAMES',
                'VK_INSTANCE_LAYERS','VK_ADD_DRIVER_FILES','MESA_VK_WSI_DEBUG','FE_ZINK_XIMAGE'):
        os.environ.pop(key,None)
    env=dict(VK_DRIVER_FILES=str(kit/'radeon_xclipse_icd.aarch64.json'),
             MESA_LOADER_DRIVER_OVERRIDE='zink',GALLIUM_DRIVER='zink',
             LIBGL_KOPPER_DISABLE='false',LIBGL_KOPPER_DRI2='true',MESA_SHADER_CACHE_DISABLE='true')
    def gate(cmd,marker,seconds=25,**extra):
        if (run/'stop').exists():raise RuntimeError('Stopped before GPU operation')
        print('OE_GPU checking',cmd[0].name,*cmd[1:],flush=True)
        try:
            result=sp.run(cmd,env={**os.environ,**env,**extra},stdout=sp.PIPE,
                          stderr=sp.STDOUT,text=True,errors='replace',timeout=seconds)
        except sp.TimeoutExpired as e:
            evidence('RADV',e.output)
            raise RuntimeError('RADV timeout. Do not retry.')
        if result.returncode or marker not in result.stdout.splitlines():
            evidence('RADV',result.stdout)
            raise RuntimeError(f'RADV gate failed {cmd[0]} exit={result.returncode}')
        if cmd[0].name=='live':
            require_ximage(result.stdout,'64x64')
        for line in result.stdout.splitlines():
            if line.startswith(('OE_GPU ','GL_RENDERER = ')):
                print('OE_GPU RADV',line[:200],flush=True)
        print('OE_GPU',marker,flush=True)
    gate([prefix/'bin/device','eligible',node],'ELIGIBILITY failures=0',
         LD_LIBRARY_PATH=str(prefix/'lib'))
    for binary,step in [('stage2_compute','device'),('stage2_compute','empty'),
                        ('stage2_compute','compute'),('stage3_graphics','gfxempty'),
                        ('stage3_graphics','triangle'),('stage4_zink','zink')]:
        debug=dict(RADV_XCLIPSE_LOG='1',VK_LOADER_DEBUG='error,warn',RADV_DEBUG='startup') if step=='device' else {}
        gate([kit/binary,step],'PASS '+step,**debug)
    # Preserve the image's verified offscreen Zink. Use the same mapped
    # transfer for live EGL, GLX and every subsequent Pantheon process.
    env.update(ximage_environment())
    print('OE_GPU Mesa 26.1 Zink XImage selected for Xvfb',flush=True)
    gate([kit/'live'],'PASS live EGL X11 X4FB 491520 pixels',65)
    if (run/'stop').exists():raise RuntimeError('Stopped before GLX')
    try:name=probe(env)
    except (sp.CalledProcessError,sp.TimeoutExpired) as e:
        evidence('GLX',e.output)
        raise
    if not verified_zink(name):
        raise RuntimeError('Unexpected Zink renderer '+name)
    return env,name

def verified_zink(name):
    """Check GLX after the Vulkan probe verifies the only exposed GPU."""
    label=name.lower()
    return ('zink' in label and 'radv' in label and
            ('radv ariel' in label or 'radv titan' in label or
             ('xclipse' in label and '540' in label)) and
            not any(x in label for x in ('llvmpipe','lavapipe','softpipe','software','swiftshader')))
