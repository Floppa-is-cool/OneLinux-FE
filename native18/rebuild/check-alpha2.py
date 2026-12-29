"""Verify same-image upgrade table and forced home write failure without touching a tablet."""
from pathlib import Path
import hashlib,os,tempfile
from unittest.mock import patch
assets=Path('app-linux/app/src/main/assets')
def manifest(path):
    return {n:h for h,n in (line.split() for line in path.read_text().splitlines())}
prev=Path('compat/v201.sha256')
assert hashlib.sha256(prev.read_bytes()).hexdigest()=='794f5c3da3a36d36491fc7683e6d2aa3c226799244f3231b6970eb042c65bb40'
old,new=manifest(prev),manifest(assets/'stage.sha256')
assert old.keys()==new.keys()
helper=(assets/'root/oneos_linux_root.sh').read_text()
for name in old:
    row,=[r.split() for r in helper.splitlines() if r.startswith(name+' ')]
    assert row[-2:]==[old[name],new[name]]
assert {n for n in old if old[n]!=new[n]}=={'guest_start.sh','linux/selector.py','linux/fe-session.py','linux/fe-panel.py'}
print('PASS Alpha 1 migration pins and unchanged upstream switch and return')
src=(assets/'x520/linux/fe-session.py').read_text()
src=src[:src.index('    x=desk=panel=frames=control=None')].replace("Path('/home/pantheon')","original")
cwd=Path.cwd()
with tempfile.TemporaryDirectory() as work,patch.dict(os.environ):
    original=Path(work)/'original'
    original.mkdir()
    os.environ['HOME']=str(original)
    state={'original':original}
    exec(src,state)
    state['run']=Path(work)
    try:
        with patch('tempfile.NamedTemporaryFile',side_effect=PermissionError('fixture')):
            state['main']()
        assert Path.home()==Path(work)/'temporary-home'==Path.cwd()
        assert not list(original.iterdir())
        assert (Path.home()/'.config/user-dirs.dirs').is_file()
    finally:os.chdir(cwd)
print('PASS private temporary home after denied write')
