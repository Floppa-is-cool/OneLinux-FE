"""Non-root installation tests. No switcher execution. No Android operations."""
from pathlib import Path
import tempfile,hashlib,zipfile,subprocess,sys,os
assert os.getuid()!=0
img=Path('out/OneLinux-FE-0.20-arm64.raw').resolve()
apk=zipfile.ZipFile('app-linux/app/build/outputs/apk/debug/app-debug.apk')
zipfile_in=zipfile.ZipFile(sys.argv[1])
prefix='OneOS-b7d466449c9e3e6f40124d1541b2a5a5888d6b57/switcher/assets/'
manifest=apk.read('assets/stage.sha256')
helper=apk.read('assets/root/oneos_linux_root.sh').decode()
assert helper==Path('app-linux/app/src/main/assets/root/oneos_linux_root.sh').read_text()
assert 'assets/x520/oneos_switch.sh' not in apk.namelist()
with img.open('rb') as f:sha=hashlib.file_digest(f,'sha256').hexdigest()
assert 'IMAGE='+sha in helper
assert 'INDEX='+hashlib.sha256(manifest).hexdigest() in helper
with tempfile.TemporaryDirectory(dir='out') as folder:
 w=Path(folder).resolve();stage=w/'oneos';cache=w/'cache';src=cache/'stage-123abc'
 src.mkdir(parents=True);(src/'x520.sha256').write_bytes(manifest)
 for row in manifest.decode().splitlines():
  h,name=row.split('  ')
  key='assets/x520/'+name
  data=apk.read(key) if key in apk.namelist() else zipfile_in.read(prefix+name)
  assert hashlib.sha256(data).hexdigest()==h
  dest=src/name;dest.parent.mkdir(exist_ok=True,parents=True);dest.write_bytes(data)
 print('PASS APK, upstream ZIP, manifest, EROFS identity')
 # Retain installer and preflight only. No dispatch body, root or Android service.
 helper=helper.split('        mkdir -p "$STAGE/data"')[0]+'        exit 97;;\n    *) exit 99;;\nesac\n'
 helper=helper.replace('preflight|launch)','preflight)')
 for n in ('mke2fs','e2fsck','surfaceflinger'):
  helper=helper.replace('/system/bin/'+n,'/bin/true')
 for n in ('event10','event8','event0','event1'):
  helper=helper.replace('/dev/input/'+n,'/dev/null')
  helper=helper.replace('/sys/class/input/'+n+'/device/name',str(w/n))
 (w/'event0').write_text('gpio_keys')
 (w/'event1').write_text('s2mpu15-power-keys')
 for node,driver in [('renderD128','sgpu'),('card1','exynos-drm')]:
  (w/node).write_text('DRIVER='+driver+'\n')
  helper=helper.replace('/sys/class/drm/'+node+'/device/uevent',str(w/node))
 helper=helper.replace('/sys/class/input/event$input/device/name',str(w)+'/event$input')
 (w/'event8').write_text('sec_e-pen');(w/'event10').write_text('sec_touchscreen')
 (w/'filesystems').write_text('erofs\noverlay\n')
 helper=helper.replace('/proc/filesystems',str(w/'filesystems'))
 assert 'nsenter -' not in helper and 'setsid /' not in helper and 'ONEOS_RETURN_MODE=' not in helper
 helper=helper.replace('/data/local/tmp',str(w)).replace('/data/user/0/com.oneos.linux.x520.nativeport.radv1/cache',str(cache))
 helper=helper.replace('= 0:700',f'= {os.getuid()}:700').replace('[ "$(id -u)" = 0 ]',f'[ "$(id -u)" = {os.getuid()} ]')
 helper=helper.replace('cp "$src" "$tmp"','ln -f "$src" "$tmp"') # Same filesystem, avoids a 391 MiB copy
 helper=helper.replace('chown 0:0 "$tmp"','true')
 shim=w/'busybox'
 shim.write_text('#!/bin/sh\ncase "$1" in --list) echo "nsenter\nsetsid\ntail\nawk\nunshare\nlosetup\nchroot";; losetup) echo "$LOOPS";; sha256sum|mv|od|flock) exec "$@";; *) exit 3;; esac\n')
 shim.chmod(0o700)
 fp='samsung/gts10fewifieea/gts10fewifi:17/CP2A.260605.016/X520XXUBDZJA_OXMBDZJA:user/release-keys'
 mock=f'''BB={shim}
getevent() {{ exit 98; }}
resetprop() {{ exit 98; }}
df() {{ echo "mock 0 0 18874368"; }}
cmd() {{ echo "package:android uid:1000"; }}
getenforce() {{ echo Enforcing; }}
getprop() {{
case "$1" in
ro.product.model) echo "$MODEL";;
ro.build.fingerprint) echo '{fp}';;
ro.build.version.security_patch) echo 2026-09-05;;
ro.build.version.oneui) echo 90000;;
ro.product.cpu.abi) echo arm64-v8a;;
ro.hardware.egl|ro.hardware.vulkan) echo samsung;;
init.svc.zygote|init.svc.surfaceflinger|init.svc.audioserver|init.svc.servicemanager) echo running;;
esac
}}
'''
 helper=helper[:helper.index('BB=""')]+mock+helper[helper.index('die()'):]
 mounts=w/'mounts'
 mounts.write_text('normal')
 helper=helper.replace('/proc/1/mountinfo',str(mounts)).replace('/proc/self/mountinfo',str(mounts))
 def run(*args,ok=True,loops='', model='SM-X520',body=''):
  r=subprocess.run(['sh','-c',helper,'test',*args],env={'LOOPS':loops,'MODEL':model,'PATH':'/usr/bin:/bin'},capture_output=True,text=True,input=body)
  assert (r.returncode==0)==ok,(r.returncode,r.stdout,r.stderr)
  return r.stdout
 import shutil
 assert run('inspect-stage').strip()=='EMPTY'
 run('inspect-stage','other',ok=False)
 stage.mkdir(mode=0o700)
 run('inspect-stage',ok=False)
 (stage/'x520.sha256').write_text('other project')
 run('inspect-stage',ok=False)
 assert (stage/'x520.sha256').read_text()=='other project'
 stage.rename(w/'preserved')
 stage.symlink_to(w/'preserved')
 run('inspect-stage',ok=False)
 stage.unlink()
 print('PASS absent, unknown, missing manifest and symlink cases')
 for series,revision in [('201','73e60141a87808adf4effeebc1beaa46564760d6'),('202','ca6e92b67472025da4f0a45a3dc1280a33206b0b'),('203','48acb56a81c5e3fce4a6ea1280b2d1c1834689e8'),('204','e4c0ca0b4c13a11a0569c4d05c16bf9def3b2484'),('205','414791c818ad752efb022fd245e30c2a3bedd1bd'),('206','0a919d29a31a679f5fe1bf5d99abac17df42f9d2'),('207','fbad9eb7ffee50e50c3850226a92aa697b8d3319'),('208','dbf0e89438d8072fccaf16042f48ac08ea6695cf'),('209','6ba8d1761dde67796ea92d0e4e3dc592e14086cf'),('210','d1be969db01e2dd88e140faaa7bca804482c6a72')]:
  old_files=w/('files-'+series)
  old_files.mkdir()
  import io,tarfile
  data=subprocess.check_output(['git','-C','..','archive',revision+':native18/stage'])
  with tarfile.open(fileobj=io.BytesIO(data)) as archive:
   archive.extractall(old_files,filter='data')

  old=Path('compat/v'+series+'.sha256')
  stage.mkdir(mode=0o700)
  shutil.copyfile(old,stage/'x520.sha256')
  for row in old.read_text().splitlines():
   h,name=row.split('  ')
   dest=stage/name;dest.parent.mkdir(exist_ok=True,parents=True)
   source=old_files/name
   data=source.read_bytes() if source.exists() else zipfile_in.read(prefix+name)
   assert hashlib.sha256(data).hexdigest()==h,name
   dest.write_bytes(data)
   if name.endswith(('.sh','oe-start')):dest.chmod(0o755)
  (stage/'persist.img').write_bytes(b'owner-home')
  (stage/'linux/user.env').write_text('ONEOS_GPU=sw\n')
  if series in ('201','202','203','204','205','206','207','208','209','210'):
   (stage/'system.raw').hardlink_to(img)
   (stage/'rootfs.distro').write_text('elementary\n')
  def state():
   return {str(x.relative_to(stage)):(x.stat().st_ino,x.stat().st_size,x.stat().st_mtime_ns) for x in stage.rglob('*') if x.is_file()}
  start=state()
  tag='LEGACY-'+series
  args=['update-stage',src,tag]
  assert run('inspect-stage').strip()==tag
  # The root helper must keep this same manifest locked through the update.
  import fcntl
  with (stage/'x520.sha256').open('rb') as guard:
   fcntl.flock(guard,fcntl.LOCK_EX|fcntl.LOCK_NB)
   run(*args,ok=False)
   assert state()==start
  run('status',ok=False)
  run('inspect-stage',loops=str(stage/'persist.img'),ok=False)
  run(*args,model='SM-X526B',ok=False)
  run(*args,loops=str(stage/'system.raw'),ok=False)
  mounts.write_text(str(stage)+'/rootfs')
  run(*args,ok=False)
  mounts.write_text('normal')
  run('update-stage',src,'LEGACY-10',ok=False)
  run('update-stage',w/'untrusted',tag,ok=False)
  assert state()==start
  target=stage/'linux/box-blur.frag'
  target.unlink()
  target.symlink_to(stage/'persist.img')
  run(*args,ok=False);target.unlink()
  shutil.copyfile(old_files/'linux/box-blur.frag',target)
  (stage/'linux/device.env').write_text('corrupt')
  run('inspect-stage',ok=False)
  run(*args,ok=False)
  shutil.copyfile(old_files/'linux/device.env',stage/'linux/device.env')
  start=state()
  payload=src/'linux/radio.payload'
  saved=payload.read_bytes()
  payload.write_bytes(b'bad payload')
  run(*args,ok=False)
  payload.write_bytes(saved)
  assert all(state()[k]==v for k,v in start.items())
  # A mock mv failure leaves the old manifest committed and partially updated files.
  normal=shim.read_text()
  shim.write_text(normal.replace('case "$1" in','case "$4" in */linux/radio.payload) exit 55;; esac\ncase "$1" in'))
  run(*args,ok=False)
  shim.write_text(normal)
  assert (stage/'x520.sha256').read_bytes()==old.read_bytes()
  assert (stage/'guest_start.sh').read_bytes()==(src/'guest_start.sh').read_bytes()
  assert run('inspect-stage').strip()==tag
  backup=stage/('.oe-before-'+hashlib.sha256(old.read_bytes()).hexdigest()+'-'+hashlib.sha256(manifest).hexdigest())
  assert (backup/'guest_start.sh').read_bytes()==(old_files/'guest_start.sh').read_bytes()
  (backup/'guest_start.sh').write_bytes(b'corrupted')
  run(*args,ok=False)
  shutil.copyfile(old_files/'guest_start.sh',backup/'guest_start.sh')
  assert run(*args).strip()=='OK:updated'
  assert run('inspect-stage').strip()=='CURRENT'
  run(*args,ok=False)
  for path in ('persist.img','linux/user.env','system.raw','rootfs.distro'):
   if path in start:assert state()[path]==start[path]
  assert (stage/'persist.img').read_bytes()==b'owner-home'
  assert (stage/'linux/oe-start').stat().st_mode & 0o111
  assert 'scripts_ok=1' in run('status')
  stage.rename(w/('updated-'+series))
  print('PASS',tag,'read-only check, integrity and mount gates, bad payload rejected, backup, interruption, resume, home and base preserved')
 run('status',model='SM-X526B',ok=False)
 assert 'img_exists=0' in run('status')
 run('install-stage',src)
 run('install-stage',src,ok=False)
 assert 'scripts_ok=1' in run('status')
 print('PASS wrong model rejected, clean stage accepted, duplicate refused')
 run('write-user-env',body='ONEOS_GPU=zink\n')
 run("write-user-env",body="ONEOS_GPU=zink2\n")
 run("write-user-env",body="ONEOS_GPU=zink3\n",ok=False)
 run('write-user-env',body='ONEOS_GPU=radeonsi\n')
 run('write-user-env',body='ONEOS_SHARE=rw\n',ok=False)
 run('write-user-env',body='ONEOS_GPU=turnip\n',ok=False)
 run('write-user-env',body='ONEOS_DE=pantheon\nONEOS_SHARE=0\nONEOS_HZ=90\nONEOS_GPU=virgl\n')
 run('write-user-env',body='ONEOS_DE=pantheon\nONEOS_SHARE=0\nONEOS_HZ=90\nONEOS_GPU=sw\n')
 f=cache/'images/import_staging.raw';f.parent.mkdir();f.hardlink_to(img)
 run('install-image',f,'elementary','0'*64,ok=False)
 run('install-image',f,'elementary',sha)
 assert 'img_fstype=erofs' in run('status')
 run('install-image',f,'elementary',sha,ok=False)
 print('PASS unsafe share, wrong image ID and duplicate refused. Correct system.raw accepted')

 def snap():
  return {x.relative_to(stage):(x.stat().st_mtime_ns,x.stat().st_size) for x in stage.rglob('*')}
 before=snap()
 assert run('preflight').strip()=='OK:preflight'
 assert before==snap()
 (w/'renderD128').write_text('DRIVER=mali')
 run('preflight',ok=False)
 (w/'renderD128').write_text('DRIVER=sgpu')
 (w/'event0').write_text('unknown')
 run('preflight',ok=False)
 (w/'event0').write_text('gpio_keys')
 rt=stage/'return_to_oneui.sh'
 rt.chmod(0o644)
 run('preflight',ok=False)
 rt.chmod(0o755)
 print('PASS wrong graphics driver, changed keys and non-executable return helper refused')
 (w/'event10').write_text('unknown')
 run('preflight',ok=False)
 (w/'event10').write_text('sec_touchscreen')
 (w/'filesystems').write_text('overlay')
 run('preflight',ok=False)
 assert before==snap()
 print('PASS mocked preflight, mismatched touchscreen and missing EROFS rejected, no stage edits or dispatch')
 persist=stage/'persist.img';persist.write_text('preserve')
 base=stage/'system.raw'
 run('remove-image',persist,ok=False)
 run('remove-image',model='SM-X526B',ok=False)
 run('remove-image',loops=str(base),ok=False)
 mounts.write_text(str(stage)+'/rootfs')
 run('remove-image',ok=False)
 mounts.write_text('normal')
 base.rename(stage/'real');base.symlink_to(stage/'real')
 run('remove-image',ok=False)
 base.unlink();base.write_text('wrong')
 run('remove-image',ok=False)
 assert base.read_text()=='wrong'
 (stage/'real').replace(base)
 before=snap()
 run('remove-image')
 assert not base.exists() and persist.read_text()=='preserve'
 assert set(before)-set(snap())=={Path('system.raw')}
 run('remove-image',ok=False)
 run('install-image',f,'elementary',sha)
 assert 'img_fstype=erofs' in run('status') and persist.read_text()=='preserve'
 print('PASS active mounts, loop, wrong device, path argument, link, unknown image refused. Removed only system.raw and reinstalled with persistence intact')
