"""Test FE stop conditions with simulated results. Never opens a device."""
import os,sys,tempfile,subprocess
from pathlib import Path
from unittest.mock import patch
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'gpu'))
import selector,native_x540
prefix=Path(sys.argv[1]).resolve()
markers=['ELIGIBILITY failures=0','PASS GFX COPY_DATA fence and guarded readback',
         'PASS draw 4096 pixels','PASS live EGL X11 X4FB 16384 pixels']
real=subprocess.run
for fail in range(6):
    calls=[]
    def mock(cmd,**opts):
        if cmd[0]=='sha256sum':return real(cmd,**opts)
        idx=len(calls)
        calls.append(cmd[0].name)
        assert opts['env']['GALLIUM_DRIVER']=='radeonsi' and opts['timeout']==25
        if idx==fail==2:raise subprocess.TimeoutExpired(cmd,25)
        return subprocess.CompletedProcess(cmd,0,markers[idx] if idx!=fail else 'missing')
    def glx(env):
        calls.append('glx')
        return 'llvmpipe' if fail==4 else native_x540.RENDERER
    with tempfile.TemporaryDirectory() as d,patch.dict(os.environ,DISPLAY=':47'),patch('os.getuid',return_value=12000),patch('subprocess.run',mock),patch.object(selector,'check_render_node') as classify:
        try:selector.desktop_trial(Path(d),glx,prefix)
        except RuntimeError:assert fail<5
        else:assert fail==5
        assert classify.call_count==int(fail>0)
        assert calls==['device','device','render','live','glx'][:fail+1]
        try:selector.desktop_trial(Path(d),glx,prefix)
        except FileExistsError:pass
        else:raise AssertionError('duplicate trial')
print('PASS simulated stage ordering, missing markers, timeout, software rejection and duplicate refusal')
