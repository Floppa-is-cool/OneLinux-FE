"""Opt-in RadeonSI selection for a separately prepared local DRI3 lab session."""
import ctypes as C
import hashlib
import os
from pathlib import Path
import stat
import subprocess
import sys

MANIFEST = 'c01a8e2ab74ce6f90126579209472aee9a19b10054f94284b9768966251fb711'
RENDERER = 'Samsung Xclipse 540 (experimental) (radeonsi, rembrandt, ACO, DRM 3.49'
FIRMWARE = 'CP2A.260605.016.X520XXUBDZJA'

class ScreenIterator(C.Structure):
    _fields_ = [('data', C.POINTER(C.c_uint32)), ('remaining', C.c_int),
                ('index', C.c_int)]

class OpenCookie(C.Structure):
    _fields_ = [('sequence', C.c_uint)]

def bind(library, name, result, *arguments):
    function = getattr(library, name)
    function.restype = result
    function.argtypes = arguments
    return function

def verify_provider(display, node):
    """Query the default X screen for its DRM fd without submitting GPU work."""
    xcb = C.CDLL('libxcb.so.1')
    dri3 = C.CDLL('libxcb-dri3.so.0')
    libc = C.CDLL('libc.so.6')
    ptr, uint = C.c_void_p, C.c_uint32
    connect = bind(xcb, 'xcb_connect', ptr, C.c_char_p, C.POINTER(C.c_int))
    failed = bind(xcb, 'xcb_connection_has_error', C.c_int, ptr)
    disconnect = bind(xcb, 'xcb_disconnect', None, ptr)
    setup = bind(xcb, 'xcb_get_setup', ptr, ptr)
    roots = bind(xcb, 'xcb_setup_roots_iterator', ScreenIterator, ptr)
    advance = bind(xcb, 'xcb_screen_next', None, C.POINTER(ScreenIterator))
    open_device = bind(dri3, 'xcb_dri3_open', OpenCookie, ptr, uint, uint)
    reply = bind(dri3, 'xcb_dri3_open_reply', ptr, ptr, OpenCookie, C.POINTER(ptr))
    descriptors = bind(dri3, 'xcb_dri3_open_reply_fds', C.POINTER(C.c_int), ptr, ptr)
    free = bind(libc, 'free', None, ptr)
    screen = C.c_int()
    connection = connect(display.encode(), C.byref(screen))
    if not connection:
        raise ValueError('X11 connection allocation failed')
    response = None
    error = ptr()
    opened = []
    try:
        if failed(connection):
            raise ValueError('Could not authenticate to the local X server')
        iterator = roots(setup(connection))
        if not 0 <= screen.value < iterator.remaining:
            raise ValueError('Invalid X11 screen')
        for _ in range(screen.value):
            advance(C.byref(iterator))
        cookie = open_device(connection, iterator.data[0], 0)
        response = reply(connection, cookie, C.byref(error))
        if not response or error:
            raise ValueError('X server rejected DRI3 Open')
        count = C.c_uint8.from_address(response + 1).value
        if count:
            fds = descriptors(connection, response)
            if not fds:
                raise ValueError('DRI3 reply did not supply its descriptors')
            opened = list(fds[:count])
        if len(opened) != 1:
            raise ValueError('Expected exactly one DRI3 device descriptor')
        actual = os.fstat(opened[0])
        expected = node.stat()
        if not stat.S_ISCHR(actual.st_mode) or not stat.S_ISCHR(expected.st_mode):
            raise ValueError('DRI3 did not return a DRM character device')
        if actual.st_rdev != expected.st_rdev:
            raise ValueError('Default X screen uses a different DRM device')
    finally:
        for fd in opened:
            os.close(fd)
        free(response)
        free(error)
        disconnect(connection)

def verify_stages(logs):
    required = {
        'info': ('INFO queries complete', 'ELIGIBILITY failures=0'),
        'buffers': ('PASS GFX COPY_DATA fence and guarded readback',),
        'offscreen': ('4096 pixels correct',),
        'threads': ('4096 pixels correct', 'PASS worker UBO and two-axis readback'),
        'x11': ('4096 pixels correct', 'GLX swap and XGetImage verified'),
    }
    for stage, markers in required.items():
        for suffix in ('.process-exit', '.exit'):
            if (logs / (stage + suffix)).read_text().strip() != '0':
                raise ValueError('Validation failed at ' + stage)
        lines = (logs / (stage + '.log')).read_text().splitlines()
        if not set(markers).issubset(lines):
            raise ValueError('Missing evidence at ' + stage)
        if stage in ('offscreen', 'threads', 'x11'):
            if not any(x.startswith('GL_RENDERER=' + RENDERER) for x in lines) or not (
                    {'GL fence result=0x911a', 'GL fence result=0x911c'} & set(lines)):
                raise ValueError('Renderer or fence mismatch at ' + stage)

def candidate(kit):
    if os.uname().machine != 'aarch64':
        raise ValueError('ARM64 required')
    envfile = Path('/run/one-elementary/x540-host')
    if envfile.read_text().splitlines() != ['SM-X520', FIRMWARE, 'Enforcing']:
        raise ValueError('Exact model and enforcing firmware attestation required')
    display = os.environ.get('DISPLAY', '')
    if not display.startswith(':') or not display[1:].isdigit():
        raise ValueError('Local X11 required')
    info = subprocess.check_output(['xdpyinfo', '-display', display], text=True, timeout=10)
    if not {'DRI3', 'Present'} <= set(info.split()):
        raise ValueError('Required X11 extensions are missing')
    prefix = kit / 'x540'
    sums = prefix / 'SHA256SUMS'
    if hashlib.sha256(sums.read_bytes()).hexdigest() != MANIFEST:
        raise ValueError('Wrong exp1.2 binary manifest')
    subprocess.run(['sha256sum', '--strict', '--quiet', '-c', sums.name],
                   cwd=prefix, check=True, timeout=30)
    node = Path('/dev/dri/renderD128')
    meta = node.stat()
    if not stat.S_ISCHR(meta.st_mode):
        raise ValueError('Expected an SGPU render node')
    boot = Path('/proc/sys/kernel/random/boot_id').read_text().strip()
    identity = f'{boot}\n{node}\n{os.major(meta.st_rdev):x}:{os.minor(meta.st_rdev):x}\n{MANIFEST}  x540/SHA256SUMS\n'
    expected = hashlib.sha256(identity.encode()).hexdigest() + '  -'
    if (kit / '.session').read_text().strip() != expected:
        raise ValueError('Validation must match this boot and render node')
    verify_stages(kit / 'logs')
    if (kit / 'logs' / 'display').read_text().strip() != display:
        raise ValueError('X11 validation must use this display')
    subprocess.run([sys.executable, '-I', '-B', __file__, display, str(node)],
                   check=True, timeout=12)
    # A persistent marker prevents automatic retry after a test, fault or interruption.
    with (kit / 'logs' / 'pantheon.start').open('x') as marker:
        marker.write(display + '\n')
        marker.flush()
        os.fsync(marker.fileno())
    return {
        'LD_LIBRARY_PATH': str(prefix / 'lib'),
        'LIBGL_DRIVERS_PATH': str(prefix / 'lib/dri'),
        'GBM_BACKENDS_PATH': str(prefix / 'lib/gbm'),
        'GBM_BACKEND': 'dri',
        'MESA_LOADER_DRIVER_OVERRIDE': 'radeonsi',
        'X540_EXPERIMENTAL': '1',
        'mesa_glthread': 'false',
        'GALLIUM_THREAD': '0',
        'MESA_SHADER_CACHE_DISABLE': 'true',
        'LIBGL_ALWAYS_SOFTWARE': '0',
        'GALLIUM_DRIVER': 'radeonsi',
    }

if __name__ == '__main__':
    if len(sys.argv) != 3:
        raise SystemExit('Usage: native_x540.py DISPLAY RENDER_NODE')
    try:
        verify_provider(sys.argv[1], Path(sys.argv[2]))
    except (OSError, ValueError) as err:
        raise SystemExit(str(err))
    print('DRI3 returned the expected render device')
