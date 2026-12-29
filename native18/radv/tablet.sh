#!/system/bin/sh
set -eu
trap 'code=$?; if [ "$code" != 0 ]; then echo "OE_GPU diagnostic stopped exit=$code"; fi' EXIT
umask 077
cd "$(dirname "$0")"
case "${1:-}" in device|compute|triangle|zink|x11) ;; *) exit 64;; esac
[ "$(id -u)" = 0 ]
[ "$(getprop ro.product.model)" = SM-X520 ]
[ "$(getprop ro.build.version.incremental)" = X520XXUBDZJA_OXMBDZJA ] || { echo "Unsupported build"; exit 1; }
[ "$(getenforce)" = Enforcing ]
grep -qx DRIVER=sgpu /sys/class/drm/renderD128/device/uevent
meta=/sys/dev/char/226:128/device/drm/renderD128
[ "$(readlink -f "$meta")" = "$(readlink -f /sys/class/drm/renderD128)" ]
[ "$(cat "$meta/dev")" = 226:128 ]
[ -c /dev/dri/renderD128 ]
for bb in /data/adb/ksu/bin/busybox /data/adb/ap/bin/busybox /data/adb/magisk/busybox; do
    if [ -x "$bb" ]; then break; fi
done
[ -x "$bb" ]
if [ "$#" = 1 ]; then
    echo "OE_GPU private namespace, enforcing"
    exec "$bb" unshare -m /system/bin/sh ./run.sh "$1" private
fi
[ "$2" = private ]
[ "$(readlink /proc/self/ns/mnt)" != "$(readlink /proc/1/ns/mnt)" ]
"$bb" mount --make-rprivate /
image=/data/local/tmp/oneos/system.raw
[ -f "$image" ] && [ ! -L "$image" ] || exit 1
echo "48a206d60e2967be6a55119450d3a674a703994d50b67a63dbae0f12e9a5720e  $image" | "$bb" sha256sum -c -
loops=$("$bb" losetup -a)
case "$loops" in *"$image"*) echo "Image busy"; exit 1;; esac
r=$("$bb" mktemp -d /data/local/tmp/fe-diag.XXXXXX)
cleanup() {
    code=$?
    if [ "$code" != 0 ]; then echo "OE_GPU diagnostic stopped exit=$code"; fi
    "$bb" umount -l "$r" 2>/dev/null || true
    rmdir "$r" 2>/dev/null || true
}
trap cleanup EXIT
echo 'OE_GPU mount verified EROFS read only'
"$bb" mount -t erofs -o loop,ro,nosuid,nodev "$image" "$r"
for dir in tmp run sys dev; do
    echo "OE_GPU temporary mount $dir"
    "$bb" mount -t tmpfs -o mode=755,size=96m,nosuid,nodev tmpfs "$r/$dir"
done
echo "OE_GPU private proc"
"$bb" mount -t proc -o nosuid,nodev,noexec,hidepid=2 proc "$r/proc"
mkdir -p "$r/tmp/radv" "$r/tmp/fb" "$r/tmp/.X11-unix" "$r/run/user/12000" "$r/run/one-elementary" "$r/dev/shm" "$r/dev/dri" "$r$meta"
chmod 1777 "$r/tmp" "$r/tmp/.X11-unix" "$r/dev/shm"
chmod 755 "$r/tmp/radv" "$r/run/user" "$r/run/one-elementary" "$r/dev/dri"
chmod 755 "$r/sys/dev" "$r/sys/dev/char" "$r/sys/dev/char/226:128" "$r/sys/dev/char/226:128/device" "$r/sys/dev/char/226:128/device/drm"
chown 12000:12000 "$r/run/user/12000" "$r/tmp/fb"
for node in null zero random urandom dri/renderD128; do
    touch "$r/dev/$node"
    "$bb" mount --bind "/dev/$node" "$r/dev/$node"
done
ln -s /proc/self/fd "$r/dev/fd"
for src in "$meta" /sys/fs/selinux/enforce; do
    dst=$r$src
    if [ "$src" != "$meta" ]; then dst=$r/run/enforce; touch "$dst"; fi
    "$bb" mount --bind "$src" "$dst"
    "$bb" mount -o remount,bind,ro,nosuid,nodev,noexec "$src" "$dst"
done
# INSERT_SGPU_DISCOVERY
stage_sgpu_platform /sys "$r/sys"
echo "OE_GPU SGPU platform subsystem and uevent staged"
echo 'OE_GPU verify temporary payload'
for file in out/*; do
    [ -f "$file" ] && [ ! -L "$file" ] || exit 1
    cp "$file" "$r/tmp/radv/"
done
chmod 644 "$r/tmp/radv/"*
chmod 755 "$r/tmp/radv/live" "$r/tmp/radv/stage2_compute" "$r/tmp/radv/stage3_graphics" "$r/tmp/radv/stage4_zink"
(cd "$r/tmp/radv"; echo '@MANIFEST@  SHA256SUMS' | "$bb" sha256sum -c -; "$bb" sha256sum -c SHA256SUMS)
cp "$r/tmp/radv/"*.frag "$r/run/one-elementary/"
chmod 644 "$r/run/one-elementary/"*
[ "$(getenforce)" = Enforcing ]
echo "OE_GPU starting $1 as uid 12000"
"$bb" chroot "$r" /usr/bin/setpriv --reuid=12000 --regid=12000 --clear-groups --no-new-privs \
    /usr/bin/env -i PATH=/usr/bin:/bin HOME=/run/user/12000 LANG=C.UTF-8 XDG_RUNTIME_DIR=/run/user/12000 \
    /usr/bin/python3 -B -u /tmp/radv/diagnose.py "$1"
[ "$(getenforce)" = Enforcing ]
