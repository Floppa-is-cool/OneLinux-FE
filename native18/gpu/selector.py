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
    requested=os.getenv('FE_GPU')=='1'
    print('OE_GPU VirGL endpoint available' if requested else 'OE_GPU testing software',flush=True)
    kit=os.getenv('FE_NATIVE_X540')
    env,renderer=choose(run,requested,native=Path(kit) if kit else None)
    os.environ.pop('VTEST_SOCKET_NAME',None)
    os.environ.update(env)
    print('OE_GPU GLX Gala resources compiled and linked, pixels passed, selected '+renderer,flush=True)
    line='OpenGL renderer string: '+renderer
    (run/'renderer').write_text(line+'\n')
    print('X520 GLX triangle and X11 pixels verified • '+line,flush=True)
