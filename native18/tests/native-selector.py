"""The production/default path skips native. An explicit native failure is never retried."""
from pathlib import Path
from unittest.mock import patch
import sys
sys.path.insert(0, 'gpu')
import selector
import native_x540

class VirglSocket:
    def __truediv__(self, _): return self
    def is_socket(self): return True

def probe(env):
    return {'llvmpipe': 'llvmpipe (test)', 'virpipe': 'virgl (Samsung Xclipse 540)',
            'radeonsi': native_x540.RENDERER + ')'}[env['GALLIUM_DRIVER']]

with patch.object(native_x540, 'candidate', side_effect=ValueError('DRI3 unavailable')) as gate:
    assert selector.choose(VirglSocket(), True, probe)[0]['GALLIUM_DRIVER']=='virpipe'
    gate.assert_not_called()
    assert selector.choose(VirglSocket(), True, probe, native=Path('/private'))[0]['GALLIUM_DRIVER']=='virpipe'
    gate.assert_called_once()
with patch.object(native_x540, 'candidate', return_value={'GALLIUM_DRIVER':'radeonsi'}) as gate:
    assert selector.choose(Path('/missing'), False, probe, native=Path('/private'))[0]['GALLIUM_DRIVER']=='radeonsi'
    gate.assert_called_once()
with patch.object(native_x540, 'candidate', return_value={'GALLIUM_DRIVER':'radeonsi'}) as gate:
    assert selector.choose(Path('/missing'), False, lambda env:'llvmpipe (test)', native=Path('/private'))[0]['GALLIUM_DRIVER']=='llvmpipe'
    gate.assert_called_once()
print('PASS default, explicit native, validation rejection and renderer mismatch fallback')

import tempfile, subprocess
with patch.object(native_x540, 'candidate', return_value={'GALLIUM_DRIVER':'radeonsi'}):
    calls=[]
    def hang(env):
        calls.append(env['GALLIUM_DRIVER'])
        raise subprocess.TimeoutExpired('trial',30)
    try: selector.choose(VirglSocket(), True, hang, native=Path('/private'))
    except subprocess.TimeoutExpired: pass
    else: raise AssertionError('timeout ignored')
    assert calls == ['radeonsi']

with tempfile.TemporaryDirectory() as d:
    logs=Path(d)
    for stage in ['info','buffers','offscreen','threads','x11']:
        for ext in ['.exit','.process-exit']:
            (logs/(stage+ext)).write_text('0')
        (logs/(stage+'.log')).write_text('\n'.join([
            'INFO queries complete','ELIGIBILITY failures=0',
            'PASS GFX COPY_DATA fence and guarded readback','4096 pixels correct',
            'PASS worker UBO and two-axis readback','GLX swap and XGetImage verified',
            'GL_RENDERER='+native_x540.RENDERER+')','GL fence result=0x911c']))
    native_x540.verify_stages(logs)
    (logs/'threads.log').write_text('4096 pixels correct')
    try: native_x540.verify_stages(logs)
    except ValueError: pass
    else: raise AssertionError('missing worker evidence accepted')
print('PASS Alpha 3 evidence gates and no fallback probe on a GPU timeout')
