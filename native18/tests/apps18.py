"""Read-only app inventory plus mocked transaction tests, never install packages."""
import hashlib,runpy,sys
from pathlib import Path
from unittest.mock import Mock,patch
a=runpy.run_path('guest/install-flatpak-apps')
assert (Path('stage/linux/install-flatpak-apps').read_bytes()==Path('guest/install-flatpak-apps').read_bytes())
assert hashlib.sha256(Path('stage/linux/appcenter.flatpakrepo').read_bytes()).hexdigest()=='b2506bbdcc69ee92a1b9fd59b57e01117866d276344b9386f768d6031f96e609'
summary=Path(sys.argv[1]).read_bytes()
for app in a['APPS'].values():
    assert ('app/'+app+'/aarch64/stable').encode()+b'\0' in summary,app
print('PASS ten ARM64 stable app refs in the downloaded elementary catalog')
try:a['setup']()
except PermissionError:pass
else:raise AssertionError()
rows={k:Mock() for k in a['APPS']}
call=Mock(side_effect=[RuntimeError('test failure'), 'ok'])
installed=Mock(side_effect=[{'io.elementary.calculator'},{'io.elementary.music'}])
with patch.dict(a['worker'].__globals__,dict(setup=Mock(),installed=installed,call=call,rows=rows,note=Mock(),button=Mock(),GLib=Mock(idle_add=lambda fn,*args:fn(*args)))):
    a['worker'](['Calculator','Camera','Music'])
assert call.call_count==2
for title,result in [('Calculator','Installed'),('Camera','Failed'),('Music','Installed')]:
    rows[title].set_text.assert_called_with(result)
print('PASS guest identity gate and simulated skip, failure, continued install and recheck')
