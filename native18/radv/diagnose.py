"""Private, enforcing-only diagnostic. No desktop switch."""
import os
import secrets
import struct
import subprocess as sp
import sys
import time
from pathlib import Path

kit = Path('/tmp/radv')
run = Path('/run/user/12000')


def environment():
    # Allowlist excludes inherited software flags, Vulkan layers and driver overrides.
    return dict(PATH='/usr/bin:/bin', HOME=str(run), XDG_RUNTIME_DIR=str(run),
                LANG='C.UTF-8', VK_DRIVER_FILES=str(kit/'radeon_xclipse_icd.aarch64.json'),
                MESA_LOADER_DRIVER_OVERRIDE='zink', GALLIUM_DRIVER='zink',
                MESA_SHADER_CACHE_DISABLE='true', RADV_XCLIPSE_LOG='1',
                VK_LOADER_DEBUG='error', LIBGL_KOPPER_DISABLE='false',LIBGL_KOPPER_DRI2='true')


def check(cmd, marker, env, seconds=25):
    if Path("/run/enforce").read_text().strip() != "1":
        raise RuntimeError('SELinux must remain enforcing')
    print('OE_GPU', *cmd, flush=True)
    try:
        result = sp.run(cmd, env=env, stdout=sp.PIPE, stderr=sp.STDOUT,
                        timeout=seconds, text=True, errors='replace')
    except sp.TimeoutExpired as exc:
        print(exc.stdout, flush=True)
        raise
    print(result.stdout, flush=True)
    if result.returncode or marker not in result.stdout.splitlines():
        raise RuntimeError(f'{cmd} exit {result.returncode}, expected {marker}')
    return result.stdout


def wait_file(path, child):
    for _ in range(120):
        if child.poll() is not None:
            raise RuntimeError(f'{child.args[0]} exited {child.returncode}')
        if path.exists():
            return
        time.sleep(.1)
    raise TimeoutError(path)


def presentation(env):
    auth = run/'auth'
    fields = (b'', b'47', b'MIT-MAGIC-COOKIE-1', secrets.token_bytes(16))
    auth.write_bytes(b'\xff\xff'+b''.join(struct.pack('>H', len(b))+b for b in fields))
    env.update(DISPLAY=':47', XAUTHORITY=str(auth))
    screen = run/'Xvfb_screen0'
    server = sp.Popen(['/opt/fe/bin/Xvfb', ':47', '-screen','0','2304x1440x24',
                       '-nolisten','tcp','-noreset','-auth',auth,'-fbdir',run,
                       '-extension','MIT-SHM'], env=os.environ)
    frames = None
    try:
        wait_file(screen, server)
        wait_file(Path('/tmp/.X11-unix/X47'), server)
        sp.run(['xdpyinfo'], env=env, check=True, stdout=sp.DEVNULL, timeout=10)
        if sp.run(['xdpyinfo'], env=dict(env,XAUTHORITY='/dev/null'),
                  stdout=sp.DEVNULL, timeout=10).returncode == 0:
            raise RuntimeError('X11 cookie not enforced')
        fb = Path('/tmp/fb/fb.bin')
        frames = sp.Popen(['/opt/fe/frames-arm64', screen, fb, 'stream'])
        wait_file(fb, frames)
        grid = sp.Popen(['/usr/local/bin/static-grid','--show-30s'], env=env)
        try:
            time.sleep(2)
            if grid.poll() is not None:
                raise RuntimeError('Static grid failed to map')
            sp.run([sys.executable,'-I','/opt/fe/frame-audit.py','--pattern'],
                   timeout=15,check=True)
        finally:
            grid.terminate()
            grid.wait(timeout=5)
        from selector import ximage_environment,require_ximage
        env.update(ximage_environment())
        output=check([kit/'live'], 'PASS live EGL X11 X4FB 491520 pixels', env, 65)
        require_ximage(output,'64x64')
        env['G_RESOURCE_OVERLAYS'] = ':'.join(
            '/io/elementary/desktop/gala/shaders/'+f+'=/run/one-elementary/'+f
            for f in ('box-blur.frag','rounded-corners.frag'))
        from selector import verified_zink
        output=sp.check_output([sys.executable,'-I',kit/'render_check.py'],env=env,timeout=25,text=True,stderr=sp.STDOUT)
        require_ximage(output,'32x32')
        print(output,flush=True)
        (renderer,)=[line[10:] for line in output.splitlines() if line.startswith('OE_RENDER ')]
        if not verified_zink(renderer):
            raise RuntimeError('Unexpected Zink renderer '+renderer)
    finally:
        for child in (frames,server):
            if child is not None:
                child.terminate()
                child.wait(timeout=5)


def main(mode):
    if os.getuid()!=12000 or mode not in ('device','compute','triangle','zink','x11'):
        raise PermissionError('Expected guest user and explicit test limit')
    os.chdir(run)
    from selector import check_render_node
    prefix = Path('/opt/x540')
    node = '/dev/dri/renderD128'
    check_render_node(prefix,node,platform=True)
    env = environment()
    check([prefix/'bin/device','eligible',node], 'ELIGIBILITY failures=0',
          dict(env, LD_LIBRARY_PATH=str(prefix/'lib')))
    for binary,step in [('stage2_compute','device'),('stage2_compute','empty'),
                        ('stage2_compute','compute'),('stage3_graphics','gfxempty'),
                        ('stage3_graphics','triangle'),('stage4_zink','zink')]:
        check([kit/binary,step], 'PASS '+step,env)
        if mode==step:
            return
    presentation(env)


if __name__=='__main__':
    main(sys.argv[1])
    print('OE_GPU diagnostic complete',sys.argv[1])
