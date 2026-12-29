"""Inspect signed APK. Run only the extracted GPU path validation in a synthetic temp tree."""
from pathlib import Path
import tempfile,hashlib,zipfile,subprocess
src=Path('app-linux/app/src/main')
apk=zipfile.ZipFile('app-linux/app/build/outputs/apk/debug/app-debug.apk')
assert len(apk.namelist())==len(set(apk.namelist()))
root=apk.read('assets/root/oneos_linux_root.sh').decode()
manifest=apk.read('assets/stage.sha256').decode()
dex=b''.join(apk.read(n) for n in apk.namelist() if n.startswith('classes') and n.endswith('.dex'))
for k in ('Vtest','GpuBridge','HardwareActivity'):
 assert ('Lcom/fahadali/oneos/ui/'+k+';').encode() in dex
for f in Path('stage').rglob('*'):
 if f.is_file():
  rel=f.relative_to('stage').as_posix()
  assert apk.read('assets/x520/'+rel)==f.read_bytes(),rel
  assert hashlib.sha256(f.read_bytes()).hexdigest()+'  '+rel in manifest,rel
print('PASS APK GPU code and all local stage components match manifest')
with tempfile.TemporaryDirectory(dir='out') as d:
 w=Path(d).resolve()
 sub='~~a-x1==/com.oneos.linux.x520.nativeport.alpha3-Y3w__==/lib/arm64'
 libs=w/'app'/sub
 libs.mkdir(parents=True)
 for f in (src/'jniLibs/arm64-v8a').glob('*.so'):
  b=apk.read('lib/arm64-v8a/'+f.name)
  assert b==f.read_bytes() and b[:5]==b'\x7fELF\x02' and b[16:20]==b'\x03\0\xb7\0'
  if f.name=='liboestart.so':assert apk.read('assets/x520/linux/oe-start')==b
  else:assert hashlib.sha256(b).hexdigest() in root
  (libs/f.name).write_bytes(b)
 print('PASS AArch64 PIE and shared library identities, server hash pins, stage launcher')
 gate=root[root.index('        # Record the signed APK'):root.index('        mkdir -p "$STAGE/data"')]
 assert 'nsenter' not in gate and 'oneos_switch' not in gate
 gate=gate.replace('/data/app/',str(w)+'/app/')
 script='''set -eu
LSTAGE=$PWD
BB=$PWD/mock
die(){ echo "$*" >&2; exit 1; }
digest(){ sha256sum "$1" | awk '{print $1}'; }
cmd(){ echo "package:$PWD/app/'''+sub.split('/lib/')[0]+'''/base.apk"; }
'''+gate
 (w/'mock').write_text('#!/bin/sh\n[ "$1" = mv ] && exec "$@"\n')
 (w/'mock').chmod(0o700)
 def check(path,expected):
  p=subprocess.run(['sh','-c',script,'test','test',str(path)],cwd=w,capture_output=True)
  assert (p.returncode==0)==expected,p.stderr
 (w/'user.env').write_text('ONEOS_GPU=virgl\n')
 check(libs,True)
 f=w/'fe-libs'
 assert f.read_text().strip()==str(libs)
 f.unlink()
 check(w/'app/other/lib/arm64',False)
 check(w/'app/../app'/sub,False)
 (libs/'liboevtest.so').write_bytes(b'changed')
 check(libs,False)
 (w/'user.env').write_text('ONEOS_GPU=sw\n')
 check('',True)
 assert not f.exists()
 print('PASS mock GPU gate accepts paired libraries, rejects mismatches, traversal and corruption, skips software')
