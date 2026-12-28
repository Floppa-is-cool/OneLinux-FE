from pathlib import Path
import shutil,hashlib,sys
assets=Path('app-linux/app/src/main/assets')
repo=Path(sys.argv[1])
s=repo/'switcher/assets'
items={p.name:p for p in s.glob('*.sh')}
for n in 'OneOSBootStatus.dex oneos_boot_icon.png zygote_exec OneOSEdmStub.dex oneos_btaudio OneOSOverlayDimen.dex'.split():items[n]=s/n
for p in Path('stage').rglob('*'):
 if not p.is_file():continue
 n=p.relative_to('stage').as_posix()
 items[n]=p
 f=assets/'x520'/n;f.parent.mkdir(exist_ok=True,parents=True);shutil.copyfile(p,f)
manifest=''.join(hashlib.sha256(items[k].read_bytes()).hexdigest()+'  '+k+'\n' for k in sorted(items))
(assets/'stage.sha256').write_text(manifest)
v=hashlib.sha256(manifest.encode()).hexdigest()
raw=Path(sys.argv[2])
with raw.open('rb') as f:rawsha=hashlib.file_digest(f,'sha256').hexdigest()
p=assets/'root/oneos_linux_root.sh'
r=(repo/'app-linux/app/src/main/assets/root'/p.name).read_text()
orig=r[r.index('    launch)'):r.index('    read-log)')]
orig=orig.replace('    launch)','''    launch)
        verify_install
        for file in return_to_oneui.sh oneos_switch.sh guest_start.sh linux/display.sh; do
            [ -f "$STAGE/$file" ] && [ -x "$STAGE/$file" ] && [ ! -L "$STAGE/$file" ] || die "Return or display helper unavailable"
        done
        [ "$(getprop ro.hardware.egl)" = samsung ] && [ "$(getprop ro.hardware.vulkan)" = samsung ] || die "Unexpected Samsung graphics stack"
        grep -qx DRIVER=sgpu /sys/class/drm/renderD128/device/uevent || die "Unexpected SGPU driver"
        grep -qx DRIVER=exynos-drm /sys/class/drm/card1/device/uevent || die "Unexpected display driver"
        [ "$(getprop init.svc.audioserver)" = running ] && [ "$(getprop init.svc.servicemanager)" = running ] || die "Android services unavailable"
        for input in 0 1; do
            name=$(cat "/sys/class/input/event$input/device/name") || die "Missing hardware keys"
            case "$input:$name" in 0:gpio_keys|1:s2mpu15-power-keys) ;; *) die "Hardware key profile mismatch";; esac
        done
        [ -x "$BB" ] && "$BB" --list | grep -qx nsenter || die "No recovery namespace support"
        for tool in setsid tail awk unshare losetup chroot; do "$BB" --list | grep -qx "$tool" || die "Missing BusyBox $tool"; done
        for bin in /system/bin/mke2fs /system/bin/e2fsck /system/bin/surfaceflinger; do [ -x "$bin" ] || die "Missing $bin"; done
        [ -c /dev/input/event8 ] && [ -c /dev/input/event10 ] || die "Missing digitizer"
        [ -r /dev/input/event8 ] && [ -r /dev/input/event10 ] || die "Input unavailable"
        apps=$(cmd package list packages -U --user 0) || die "Cannot check UID"
        echo "$apps" | grep -q 'uid:1000$' || die "Cannot verify package UIDs"
        if echo "$apps" | grep -q 'uid:12000$'; then die "Desktop UID already assigned"; fi
        free=$(df -k /data/local/tmp | tail -1 | awk '{print $4}')
        case "$free" in ''|*[!0-9]*) die "Cannot determine available storage";; esac
        [ "$free" -ge 10485760 ] || die "Allow 10 GiB free for the overlay and temporary files"
        if [ "$cmd" = launch ]; then
        [ -f "$LSTAGE/user.env" ] && [ ! -L "$LSTAGE/user.env" ] || die "Missing options"
        [ "$(grep -Ec '^ONEOS_GPU=(sw|virgl)$' "$LSTAGE/user.env")" = 1 ] || die "Unexpected GPU mode"
        while IFS= read -r line; do validate_user_env_line "$line"; done < "$LSTAGE/user.env"
        for required in ONEOS_SHARE=0 ONEOS_DE=pantheon; do grep -qx "$required" "$LSTAGE/user.env" || die "Unsupported guest options"; done
        fi
        [ -x "$BB" ] && command -v getevent >/dev/null || die "Missing busybox or getevent"
        [ "$(getprop init.svc.zygote)" = running ] && [ "$(getprop init.svc.surfaceflinger)" = running ] || die "Android services not ready"
        [ "$(cat /sys/class/input/event10/device/name)" = sec_touchscreen ] && [ "$(cat /sys/class/input/event8/device/name)" = sec_e-pen ] || die "Input profile mismatch"
        [ "$(getenforce)" = Enforcing ] || die "Unexpected initial SELinux state"
        grep -qw erofs /proc/filesystems && grep -qw overlay /proc/filesystems || die "Kernel needs EROFS and overlay"
        [ ! -e /data/local/tmp/lineage_stage ] || die "Another OneOS stage exists"
''')
orig=orig.replace('    launch)', '    preflight|launch)')
orig=orig.replace('        mkdir -p "$STAGE/data"',"""        [ -x /data/adb/ksu/bin/resetprop ] || [ -x /data/adb/ap/bin/resetprop ] || [ -x /debug_ramdisk/resetprop ] || [ -x /sbin/resetprop ] || command -v resetprop >/dev/null || die "Root manager resetprop missing"
        if [ "$cmd" = preflight ]; then echo "OK:preflight"; exit 0; fi
        mkdir -p "$STAGE/data" """)
orig=orig.replace("ONEOS_RETURN_MODE=inplace exec", "ONEOS_SPLASH_COMPONENT=com.oneos.linux.x520.nativeport/com.fahadali.oneos.ui.GapSplashActivity ONEOS_RETURN_MODE=inplace exec")
libs=assets.parent/'jniLibs/arm64-v8a'
before=Path('gpu/before-launch').read_text()
for k,f in [('SERVER','liboevtest.so'),('RENDERER','libvirglrenderer.so')]:
 before=before.replace('@'+k+'@',hashlib.sha256((libs/f).read_bytes()).hexdigest())
orig=orig.replace('        mkdir -p "$STAGE/data"',before+'        mkdir -p "$STAGE/data"')
assert 'VirGL library mismatch' in orig
assert orig.count("OK:preflight")==1
r=r[:r.index('    install-image)')]+Path('install.sh.in').read_text()+orig+r[r.index('    read-log)'):r.index('    resize-image)')]+'''    *) die "Unavailable on this profile" ;;
esac
'''
def hashes(data):
 return {line[66:]:line[:64] for line in data.splitlines()}
current=hashes(manifest)
update=Path('compat/upgrade.sh.in').read_text()
legacy=[]
for version in ('11','12','13','15','16','17','171'):
 b=Path('compat/v'+version+'.sha256').read_bytes()
 update=update.replace('@OLD'+version+'@',hashlib.sha256(b).hexdigest())
 prev=hashes(b.decode())
 assert set(prev)<=set(current)
 legacy.append(prev)
rows=[]
for name,h in current.items():
 assert all(c.isalnum() or c in '._/-' for c in name) and '..' not in name
 before=[m.get(name,'-') for m in legacy]
 if before!=[h]*len(legacy):assert name in ('guest_start.sh',) or (name.startswith('linux/') and name.count('/')==1)
 rows.append(' '.join([name,*before,h]))
update=update.replace('@TABLE@','\n'.join(rows))
r=r.replace('cmd=${1:-}',Path('guards.sh.in').read_text()+update+'\ncmd=${1:-}').replace('case "$cmd" in','''case "$cmd" in
    status|install-stage) ;;
    *) own_stage ;;
esac
case "$cmd" in''',1)
r=r.replace('    status)\n','    status)\n        if [ -e "$STAGE" ] || [ -L "$STAGE" ]; then own_stage; fi\n')
r=r.replace('kde|omarchy|cosmic','pantheon').replace('auto|turnip|hybris|zink|sw','sw|virgl').replace('ro|rw|0','0').replace('60|90|120','60|90')
r=r.replace('kwin)          target="$LOGDIR/kwin.log"','kwin)          target="$LOGDIR/display.log"')
r=r.replace('gpu-choice)    target="$LOGDIR/gpu-choice.txt" ;;','''gpu-choice)
                target="$LOGDIR/session-inner.log"
                [ -f "$target" ] && [ ! -L "$target" ] || { echo "No Linux session log yet"; exit 0; }
                report=$("$BB" grep -aE '^OE_GPU |^X520 GLX |^Rejected VirGL |^VirGL draw |Failed to (compile|link) GLSL|^RuntimeError: ' "$target" | "$BB" cut -c1-240 | "$BB" tail -n 25)
                echo "${report:-No renderer recorded in the last session}"
                exit 0 ;;
''')
assert 'gpu-choice.txt' not in r
p.write_text(r.replace('@INDEX@',v).replace('@IMAGE@',rawsha).replace('@BYTES@',str(raw.stat().st_size)))
print(v,rawsha)
target=assets/'pantheon.raw'
bundle=(Path('app-linux/app/src/main/java/com/oneos/linux/root/BundleFiles.kt')).read_text()
assert f'SIZE={raw.stat().st_size}L' in bundle and f'HASH="{rawsha}"' in bundle, 'Update BundleFiles when changing images'
if not target.exists():
 try:target.hardlink_to(raw)
 except OSError:shutil.copyfile(raw,target)
else:
 with target.open('rb') as f:assert hashlib.file_digest(f,'sha256').hexdigest()==rawsha
