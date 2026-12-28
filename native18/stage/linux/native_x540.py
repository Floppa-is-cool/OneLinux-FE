"""Opt-in RadeonSI selection for a separately prepared local DRI3 lab session."""
import hashlib
import os
from pathlib import Path
import stat
import subprocess

MANIFEST = 'dd1167e10f30af058f0eaca8c39d53eca51f739974a3c2653c6ab2d08cc58c21'
RENDERER = 'Samsung Xclipse 540 (experimental) (radeonsi, rembrandt, ACO, DRM 3.49'
FIRMWARE = 'CP2A.260605.016.X520XXUBDZJA'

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
        raise ValueError('Wrong exp1.1 binary manifest')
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
    for stage in ('info', 'buffers', 'offscreen', 'x11'):
        if (kit / 'logs' / (stage + '.exit')).read_text().strip() != '0':
            raise ValueError('Validation failed at ' + stage)
    if (kit / 'logs' / 'display').read_text().strip() != display:
        raise ValueError('X11 validation must use this display')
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
        'LIBGL_ALWAYS_SOFTWARE': '0',
        'GALLIUM_DRIVER': 'radeonsi',
    }
