"""Non-root contract checks for the exact shipped launcher. No real host requests."""
from pathlib import Path
import tempfile,os,runpy,zipfile,configparser
assert os.geteuid()!=0
source=Path('stage/linux')
app=source/'switch-oneui.py'
request=runpy.run_path(str(app))['request']
with tempfile.TemporaryDirectory() as d:
 r=Path(d)
 def yes():return True
 def refuses():
  try:request(r,yes)
  except (RuntimeError,OSError):return
  raise AssertionError('unsafe request accepted')
 refuses()
 (r/'desktop-online').touch()
 assert not request(r,lambda:False) and not (r/'oneos_return').exists()
 def nested():
  assert not request(r,yes)
  return False
 assert not request(r,nested)
 r.chmod(0o755)
 refuses()
 r.chmod(0o700)
 file=r/'oneos_return'
 file.symlink_to(r/'other')
 refuses()
 assert not (r/'other').exists()
 file.unlink()
 (r/'stop').touch()
 refuses()
 (r/'stop').unlink()
 assert request(r,yes) and file.read_bytes()==b'app\n'
 refuses()
 print('PASS inactive, canceled, duplicate, unsafe permissions, symlink, stop and confirmed request')
desktop=source/'io.oneelementary.SwitchToOneUI.desktop'
config=configparser.ConfigParser(interpolation=None)
config.read(desktop)
item=config['Desktop Entry']
assert item['Name']=='Switch to One UI' and item['Exec']=='/usr/bin/python3 -I -B /run/one-elementary/switch-oneui.py'
assert item['Terminal']=='false'
assert '/run/one-elementary:' in (source/'fe-pantheon.sh').read_text()
assert (source/'one-ui-home.png').read_bytes()==Path('app-linux/app/src/main/assets/home/assets/one-ui-home.png').read_bytes()
print('PASS app name, command, search location and original One UI Home icon')
