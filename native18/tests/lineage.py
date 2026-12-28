"""Verify stage compatibility from downloaded artifacts. Run from native16 with v9–v15 present."""
import zipfile,hashlib
from pathlib import Path
src=Path('app-linux/app/src/main')
apk=zipfile.ZipFile('app-linux/app/build/outputs/apk/debug/app-debug.apk')
manifest=apk.read('assets/stage.sha256')
helper=apk.read('assets/root/oneos_linux_root.sh').decode()
for v in range(9,16):
 z=zipfile.ZipFile(next(Path('../shared/downloads/v'+str(v)).glob('*.apk')))
 prev=z.read('assets/stage.sha256')
 digest=hashlib.sha256(prev).hexdigest()
 assert prev==(Path('compat/v'+str(15 if v==15 else min(13,max(11,v)))+'.sha256').read_bytes())
 assert digest in helper
 for item in z.namelist():
  if item.startswith('assets/x520/') and not item.endswith('/'):
   assert z.read(item)==(Path('compat/v'+str(15 if v==15 else min(13,max(11,v))))/item[12:]).read_bytes(),item
 print('PASS 0.'+str(v).zfill(2),'published stage',digest[:16])
auth=helper.split('cmd=${1:-}',1)[1]
assert 'launch) die' not in helper
assert auth.index('echo "OK:preflight"; exit 0') < auth.index('nsenter -t 1 -m')
assert auth.count('exec /system/bin/sh \'$STAGE/oneos_switch.sh\'')==2
ui=src/'java/com/fahadali/oneos/ui'
setup=(ui/'SetupProgressActivity.kt').read_text()
assert 'launchLinux' not in setup and 'handoff.authorize' not in setup
assert 'if(legacy && action.isEmpty())' in setup
assert 'boxes.all { it.isChecked }' in (ui/'SwitchConfirm.kt').read_text()
assert 'ready=refusal==null' in (ui/'EnvironmentActivity.kt').read_text()
boot=(ui/'BootProgressActivity.kt').read_text()
assert boot.index('handoff.begin()')<boot.index('m.preflight()')<boot.index('handoff.send()')<boot.index('m.launchLinux(opts)')
print('PASS static handoff sequence, installer isolated, launch behind checks and explicit user consent')
