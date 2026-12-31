"""No device operations. Check pinned upgrades, real log filter and shell selection."""
from pathlib import Path
import hashlib,os,subprocess as sp,sys,tempfile
from unittest.mock import patch
import contextlib,io,runpy
assets=Path('app-linux/app/src/main/assets')
helper=(assets/'root/oneos_linux_root.sh').read_text()
def hashes(path):return dict((name,h) for h,name in (r.split() for r in path.read_text().splitlines()))
new=hashes(assets/'stage.sha256')
assert len(new)==54
for v in ('201','202','203','204','205','206','207','208','209','210'):
    path=Path(f'compat/v{v}.sha256')
    assert hashlib.sha256(path.read_bytes()).hexdigest()+') series='+v+' ;;' in helper
    old=hashes(path)
    added={'linux/radio.payload'}
    if v<'210':added.add('linux/radv2.payload')
    if v<'209':added.update(('linux/fe-frames','linux/fe-input.py','linux/fe-audio.dex'))
    if v<'204':added.add('linux/radv.payload')
    assert new.keys()-old.keys()==added
    for name in old:
        row,=[r.split() for r in helper.splitlines() if r.startswith(name+' ')]
        assert row[-1]==new[name] and row[int(v)-212]==old[name]
    changed={k for k in old if old[k]!=new[k]}
    expected={'guest_start.sh','linux/fe-panel.py','linux/session-inner.sh'}
    if v<'209':expected|={'linux/fe-session.py','linux/fe-desktop.py'}
    if v<'208':expected.add('linux/selector.py')
    if v<'207':expected.add('linux/render_check.py')
    if '204'<=v<'208':expected.add('linux/radv.payload')
    if v<'204':expected.add('linux/fe-pantheon.sh')
    assert changed==expected,(v,changed)
    print('PASS stage transition',v,sorted(changed))
assert helper.count("exec /system/bin/sh '$STAGE/oneos_switch.sh'")==2
assert 'nativeport.radv1/com.fahadali.oneos.ui.GapSplashActivity' in helper
assert 'nativeport.radv1/cache' in helper
assert 'cmd package path --user 0 com.oneos.linux.x520.nativeport.radv1)' in helper
assert 'foreground.py' not in new
sys.path.insert(0,str(Path('gpu').resolve()))
import selector
with tempfile.TemporaryDirectory() as work:
    w=Path(work)
    captured=io.StringIO()
    real=sp.run
    calls=[]
    def mock(cmd,**k):
        if cmd[0]=='sha256sum':return real(cmd,**k)
        calls.append(cmd[1])
        if cmd[1]=='eligible':return sp.CompletedProcess(cmd,0,'ELIGIBILITY failures=0\n')
        return sp.CompletedProcess(cmd,1,'BEGIN amdgpu_device_initialize\n_amdgpu_device_initialize: amdgpu_get_auth (1) failed (-1)\n'+'cleanup\n'*80)
    with patch.dict(os.environ,DISPLAY=':47'),patch('os.getuid',return_value=12000),patch('subprocess.run',mock),patch.object(selector,'check_render_node'),contextlib.redirect_stdout(captured):
        try:selector.desktop_trial(w,prefix=Path('out/trial/x540').resolve())
        except RuntimeError as err:assert 'buffers stopped' in str(err)
        else:raise AssertionError()
    assert calls==['eligible','buffers']
    report=Path('gpu/session-report').read_text().split('exit 0 ;;')[0]
    assert report in helper
    (w/'session-inner.log').write_text('PRIVATE OMIT\n'+captured.getvalue())
    shim=w/'tool'
    shim.write_text('#!/bin/sh\nexec "$@"\n')
    shim.chmod(0o700)
    shown=sp.check_output(['sh','-ec',report],env=dict(os.environ,LOGDIR=work,BB=str(shim)),text=True)
    assert 'PRIVATE OMIT' not in shown and 'amdgpu_get_auth (1)' in shown and 'exit=1' in shown and 'BEGIN amdgpu' in shown
    print('PASS injected authentication failure, retained cause, no rendering')
with patch.dict(os.environ,XDG_RUNTIME_DIR='/unused'):
    state=runpy.run_path('stage/linux/fe-desktop.py')['panel_state']
line='0x1000003 "io.elementary.wingpanel": ("io.elementary.wingpanel" "Io.elementary.wingpanel")  2304x30+0+0  +0+0'
with patch('subprocess.run',return_value=sp.CompletedProcess([],0,'Map State: IsViewable')):
    assert state(line)['wingpanel'] and not state(line.replace('2304x30','10x10'))['wingpanel']
with patch('subprocess.run',return_value=sp.CompletedProcess([],0,'Map State: IsUnMapped')):
    assert not state(line)['wingpanel']
print('PASS visible full-width panel, hidden helper and unmapped panel')
