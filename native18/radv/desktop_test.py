"""Simulate independent desktop activation and first-failure stops."""
import contextlib, io, os, sys, tempfile
from pathlib import Path
from unittest.mock import patch
import subprocess as sp
sys.path.insert(0,str(Path('gpu').resolve()))
import selector

def execute(run,renderer,fail=None):
    calls=[]
    def mock(cmd, **kwargs):
        calls.append(cmd)
        marker=['ELIGIBILITY failures=0','PASS device','PASS empty','PASS compute',
                'PASS gfxempty','PASS triangle','PASS zink','PASS live EGL X11 X4FB 491520 pixels'][len(calls)-1]
        if cmd[0].name=='live':
            assert kwargs['env']['FE_ZINK_XIMAGE']=='1'
            marker='OE_GPU Zink XImage 64x64 stride=256 format=BGRA\n'+marker
        else:
            assert 'FE_ZINK_XIMAGE' not in kwargs['env']
        return sp.CompletedProcess(cmd,int(fail==len(calls)),marker+'\n')
    with patch('os.getuid',return_value=12000),patch.object(selector,'check_render_node'), \
         patch('subprocess.run',mock),patch('subprocess.check_output',return_value='OE_GPU Zink XImage 32x32 stride=128 format=BGRA\nOE_RENDER '+renderer), \
         patch.dict(os.environ,FE_GPU='3',DISPLAY=':47',LIBGL_ALWAYS_SOFTWARE='1',GALLIUM_DRIVER='llvmpipe'), \
         contextlib.redirect_stdout(io.StringIO()):
        try:selector.activate(run)
        except RuntimeError:
            assert fail or 'llvmpipe' in renderer
            assert not (run/'renderer').exists() and len(calls)==(fail or 8)
            return
        assert fail is None and 'llvmpipe' not in renderer and len(calls)==8
        assert 'LIBGL_ALWAYS_SOFTWARE' not in os.environ
        assert os.environ['MESA_LOADER_DRIVER_OVERRIDE']==os.environ['GALLIUM_DRIVER']=='zink'
        assert os.environ['VK_DRIVER_FILES']=='/tmp/radv/radeon_xclipse_icd.aarch64.json'
        assert os.environ['LIBGL_KOPPER_DISABLE']=='true'
        assert os.environ['LD_LIBRARY_PATH']=='/tmp/radv' and os.environ['FE_ZINK_XIMAGE']=='1'
        assert renderer in (run/'renderer').read_text()

for step in [None,*range(1,9)]:
    with tempfile.TemporaryDirectory() as d:
        execute(Path(d),'zink Vulkan 1.4(AMD Radeon Graphics (RADV ARIEL))',step)
with tempfile.TemporaryDirectory() as d:
    execute(Path(d),'zink Vulkan 1.4(llvmpipe)')
print('PASS mock desktop selection, all eight stops and software GLX rejection')

for model in ['RADV ARIEL', 'RADV TITAN', 'Xclipse 540 (RADV)']:
    assert selector.verified_zink('zink Vulkan 1.4('+model+')')
for name in ['zink RADV NAVI', 'AMD Radeon Graphics (RADV ARIEL)',
             'zink (ARIEL)', 'zink RADV ARIEL (llvmpipe)', 'zink RADV ARIEL lavapipe']:
    assert not selector.verified_zink(name)
print('PASS ARIEL, TITAN, Xclipse 540 and negative Zink labels')

for output in ('', 'OE_GPU Zink XImage 32x32 stride=128', 'PASS live EGL X11 X4FB 491520 pixels'):
    try: selector.require_ximage(output,'64x64')
    except RuntimeError: pass
    else: raise AssertionError('missing or wrong-size private transfer accepted')
print('PASS XImage transfer evidence required')
