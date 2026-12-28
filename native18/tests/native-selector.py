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
