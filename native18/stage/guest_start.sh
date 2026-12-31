#!/system/bin/sh
# SPDX-License-Identifier: Apache-2.0
# linux-x400 (unified multi-distro): guest_start.sh for Ubuntu, Debian, and Arch Linux ARM on OneOS.
STAGE=/data/local/tmp/oneos
LSTAGE="$STAGE/linux"
[ -d "$LSTAGE" ] || LSTAGE="$STAGE/x400"
R=$STAGE/rootfs
D=$STAGE/data/x400
BB=""
for c in /data/adb/ksu/bin/busybox /data/adb/ap/bin/busybox /data/adb/magisk/busybox; do
    [ -x "$c" ] && { BB=$c; break; }
done
[ -n "$BB" ] || { echo "[oneos-linux] FATAL: no busybox. Not starting the guest."; exit 1; }
say() { echo "[${DEVICE_ID:-linux}] $(date +%T) $*"; }
_CALLER_SHARE=${ONEOS_SHARE:-${X400_SHARE:-}}
_CALLER_DE=${ONEOS_DE:-${X400_DE:-}}
_CALLER_PM=${ONEOS_PLASMA_MOBILE:-${X400_PLASMA_MOBILE:-}}
_CALLER_HZ=${ONEOS_HZ:-${X400_HZ:-}}
return_if_needed(){
    rc=$?
    trap - EXIT INT TERM HUP
    set +e
    if command -v radio_stop >/dev/null; then radio_stop; fi
    if [ -d "$R/run/user/12000" ]; then (set -C; : > "$R/run/user/12000/stop") 2>/dev/null || true; fi
if [ ! -e "$STAGE/data/oneos_rec_stop" ] && [ -x "$STAGE/return_to_oneui.sh" ]; then
    say "desktop session exited unexpectedly — triggering automatic in-place return to One UI"
    mkdir -p "$STAGE/logs" 2>/dev/null || true
    "$BB" nsenter -t 1 -m -- "$BB" setsid /system/bin/sh -c \
        "cd '$STAGE' && ONEOS_RETURN_MODE=inplace exec /system/bin/sh '$STAGE/return_to_oneui.sh' > '$STAGE/logs/auto_crash_return.log' 2>&1" \
        </dev/null >/dev/null 2>&1 &
fi
    exit "$rc"
}
trap return_if_needed EXIT
trap 'exit 3' INT TERM HUP
_CALLER_GPU=${ONEOS_GPU:-${X400_GPU:-}}
_CALLER_TCAP=${ONEOS_THERMAL_CAP:-${X400_THERMAL_CAP:-}}
_CALLER_LOCK=${ONEOS_LOCKSCREEN:-}
[ -f "$LSTAGE/device.env" ] && . "$LSTAGE/device.env"
[ -f "$LSTAGE/distro.env" ] && . "$LSTAGE/distro.env"
[ -f "$LSTAGE/user.env" ]   && . "$LSTAGE/user.env"
# Canonical ONEOS_* variables with backward-compatible fallback to legacy X400_* keys
ONEOS_DISTRO=${ONEOS_DISTRO:-${X400_DISTRO:-unknown}}
ONEOS_SHARE=${ONEOS_SHARE:-${X400_SHARE:-}}
ONEOS_DE=${ONEOS_DE:-${X400_DE:-}}
ONEOS_PLASMA_MOBILE=${ONEOS_PLASMA_MOBILE:-${X400_PLASMA_MOBILE:-}}
ONEOS_HZ=${ONEOS_HZ:-${X400_HZ:-}}
ONEOS_GPU=${ONEOS_GPU:-${X400_GPU:-}}
ONEOS_THERMAL_CAP=${ONEOS_THERMAL_CAP:-${X400_THERMAL_CAP:-}}
ONEOS_LIBDIR=${ONEOS_LIBDIR:-${X400_LIBDIR:-}}
[ -n "$_CALLER_SHARE" ] && ONEOS_SHARE=$_CALLER_SHARE
[ -n "$_CALLER_DE" ]    && ONEOS_DE=$_CALLER_DE
[ -n "$_CALLER_PM" ]    && ONEOS_PLASMA_MOBILE=$_CALLER_PM
[ -n "$_CALLER_HZ" ]    && ONEOS_HZ=$_CALLER_HZ
[ -n "$_CALLER_GPU" ]   && ONEOS_GPU=$_CALLER_GPU
[ -n "$_CALLER_TCAP" ]  && ONEOS_THERMAL_CAP=$_CALLER_TCAP
[ -n "$_CALLER_LOCK" ]  && ONEOS_LOCKSCREEN=$_CALLER_LOCK
say "Linux guest ($ONEOS_DISTRO on ${DEVICE_ID:-x400}) starting in mount namespace $(readlink /proc/$$/ns/mnt)"
# S10 FE compatibility path. Original switcher owns the Android lifecycle.
set -eu
[ "$DEVICE_ID" = x520 ] && [ "$ONEOS_DISTRO" = elementary ] && [ "$ONEOS_DE" = pantheon ] || exit 3
{ [ "$ONEOS_GPU" = sw ] || [ "$ONEOS_GPU" = virgl ] || [ "$ONEOS_GPU" = radeonsi ] || [ "$ONEOS_GPU" = zink ] || [ "$ONEOS_GPU" = zink2 ]; } && [ "$ONEOS_SHARE" = 0 ] || exit 3
case "$ONEOS_HZ" in 60|90) ;; *) exit 3;; esac
[ -x "$R/usr/bin/gala" ] && [ -x "$R/opt/fe/bin/Xvfb" ] || exit 3
[ "$(readlink /proc/self/ns/mnt)" != "$(readlink /proc/1/ns/mnt)" ] || exit 3
$BB mount --make-rprivate /
mkdir -p "$D/fb" "$D/logs"
$BB mount -t tmpfs -o mode=1777,size=256m,nosuid,nodev tmpfs "$R/tmp"
$BB mount -t tmpfs -o mode=755,size=128m,nosuid,nodev tmpfs "$R/run"
$BB mount -t tmpfs -o mode=755,size=32m,nosuid tmpfs "$R/dev"
# Empty PCI enumeration for libpci on this non-PCI guest. Never expose host sysfs.
$BB mount -t tmpfs -o mode=755,size=64k,nosuid,nodev,noexec tmpfs "$R/sys"
mkdir -p "$R/sys/bus/pci/devices"
mkdir -p "$R/dev/shm" "$R/dev/pts" "$R/tmp/fb" "$R/tmp/.X11-unix" "$R/run/user/12000"
chmod 1777 "$R/tmp/.X11-unix" "$R/dev/shm"
for node in null zero random urandom; do
    : > "$R/dev/$node"
    $BB mount --bind "/dev/$node" "$R/dev/$node"
done
$BB mount -t devpts -o newinstance,ptmxmode=0666,mode=620 devpts "$R/dev/pts"
ln -s pts/ptmx "$R/dev/ptmx"
ln -s /proc/self/fd "$R/dev/fd"
$BB mount -t proc -o nosuid,nodev,noexec,hidepid=2 proc "$R/proc"
$BB mount -t tmpfs -o size=32m,mode=700,uid=12000,gid=12000,nosuid,nodev,noexec tmpfs "$D/fb"
$BB mount --bind "$D/fb" "$R/tmp/fb"
chown 12000:12000 "$R/run/user/12000"
chmod 700 "$R/run/user/12000"
cp "$LSTAGE/session-inner.sh" "$R/tmp/session-inner.sh"
chmod 644 "$R/tmp/session-inner.sh"
cp "$LSTAGE/fe-frames" "$R/tmp/fe-frames"
chmod 755 "$R/tmp/fe-frames"
[ "$(cat /sys/class/input/event10/device/name)" = sec_touchscreen ]
[ "$(cat /sys/class/input/event8/device/name)" = sec_e-pen ]
# Use the common OneOS SurfaceFlinger handoff below.

for fe in native_x540.py selector.py render_check.py fe-session.py fe-input.py fe-power.py fe-panel.py fe-desktop.py fe-pantheon.sh; do
    cp "$LSTAGE/$fe" "$R/tmp/$fe"
    chmod 644 "$R/tmp/$fe"
done
# Install into root-owned session tmpfs, preserving all files in the home directory.
OE="$R/run/one-elementary"
mkdir -p "$OE/applications"
chmod 755 "$OE" "$OE/applications" "$R/run/user"
for fe in switch-oneui.py one-ui-home.png dome.jpg box-blur.frag rounded-corners.frag install-flatpak-apps appcenter.flatpakrepo; do
    cp "$LSTAGE/$fe" "$OE/$fe"
    chmod 644 "$OE/$fe"
done
for entry in io.oneelementary.SwitchToOneUI.desktop io.oneelementary.Home.desktop io.oneelementary.InstallApps.desktop; do
    cp "$LSTAGE/$entry" "$OE/applications/$entry"
    chmod 644 "$OE/applications/$entry"
done

# No persistent resolver writes. The guest may use the existing Wi-Fi route only
# where Android permits it. Do not mount Android network or control sockets.
case "${FE_DNS:-none}" in
    none|private|vpn|interface|unvalidated|nodns|offline) net=${FE_DNS:-none} ;;
    *[!a-fA-F0-9:.,]*) exit 3 ;;
    *)
        [ -f "$R/etc/resolv.conf" ] && [ ! -L "$R/etc/resolv.conf" ] || exit 3
        printf '%s\n' "$FE_DNS" | "$BB" awk -F, '
            NF>3 {exit 1}
            {for(i=1;i<=NF;i++){
                if (!length($i) || length($i)>45) exit 1
                print "nameserver " $i
            }}' > "$OE/resolver" || exit 3
        echo 'options timeout:2 attempts:2' >> "$OE/resolver"
        chmod 644 "$OE/resolver"
        "$BB" mount --bind "$OE/resolver" "$R/etc/resolv.conf"
        net=wifi ;;
esac
# Source from the Android side only. No SSID, address, or paired device data.
snapshot() {
    base=${1:-/sys/class}
    battery=$base/power_supply/battery
    capacity=$(cat "$battery/capacity" 2>/dev/null || true)
    status=$(cat "$battery/status" 2>/dev/null || true)
    case "$capacity" in 0|[1-9]|[1-9][0-9]|100) ;; *) capacity=null;; esac
    case "$status" in
      Charging) state=CHARGING;; Discharging) state=DISCHARGING;;
      Full) state=FULL;; "Not charging") state=NOT_CHARGING;; *) state=UNKNOWN;;
    esac
    link=$(cat "$base/net/wlan0/operstate" 2>/dev/null || true)
    case "$link" in up|down|dormant) ;; *) link=unknown;; esac
    bt=unknown
    for radio in "$base"/rfkill/rfkill*; do
        [ "$(cat "$radio/type" 2>/dev/null || true)" = bluetooth ] || continue
        case "$(cat "$radio/state" 2>/dev/null || true)" in
          1) bt=unblocked;; 0|2) bt=blocked;;
        esac
    done
    printf '{"percentage":%s,"status":"%s","wlan":"%s","bluetooth":"%s"}\n' "$capacity" "$state" "$link" "$bt" > "$OE/battery.json.new"
    chmod 644 "$OE/battery.json.new"
    mv -f "$OE/battery.json.new" "$OE/battery.json"
}
# Display handoff: direct DRM/KMS (/dev/dri/card0) vs private SurfaceFlinger + wlhost
COMPOSER_SVC=""
for c in vendor.hwcomposer-3 vendor.qti.hardware.display.composer; do
    [ -n "$(getprop init.svc.$c)" ] && { COMPOSER_SVC=$c; break; }
done
[ -n "$COMPOSER_SVC" ] || COMPOSER_SVC=$(getprop | $BB sed -n 's/^\[init\.svc\.\([^]]*\)\]: \[running\]$/\1/p' | $BB grep -m1 -E 'hwcomposer|display\.composer|graphics\.composer')

    if [ -n "$COMPOSER_SVC" ]; then
        setprop ctl.stop "$COMPOSER_SVC"
        n=0; while [ $n -lt 30 ] && [ "$(getprop init.svc.$COMPOSER_SVC)" != stopped ]; do n=$((n + 1)); sleep 0.1; done
        setprop ctl.start "$COMPOSER_SVC"
        n=0; while [ $n -lt 30 ] && ! service check android.hardware.graphics.composer3.IComposer/default 2>/dev/null | grep -q ': found'; do n=$((n + 1)); sleep 0.1; done
        say "composer $COMPOSER_SVC restarted ($(getprop init.svc.$COMPOSER_SVC))"
    fi
    setprop ctl.stop surfaceflinger
    n=0
    while [ $n -lt 20 ] && pidof surfaceflinger >/dev/null; do
        n=$((n + 1)); sleep 0.1
    done
    pidof surfaceflinger >/dev/null && exit 3
    /system/bin/surfaceflinger > "$D/logs/surfaceflinger.log" 2>&1 &
    SF_PID=$!
    echo "[Pivoted Root] SurfaceFlinger PID: $SF_PID"
    n=0; while [ $n -lt 50 ] && ! service check SurfaceFlinger 2>/dev/null | grep -q ': found'; do n=$((n + 1)); sleep 0.1; done
    say "surfaceflinger $SF_PID up after $((n * 100)) ms"
# The render node subtree establishes fd type. drmGetDevices2 separately needs
# the parent platform bus and device-tree identity. Copy only enumeration keys.
stage_sgpu_platform() (
    set -eu
    source_sys=$1
    guest_sys=$2
    rel=dev/char/226:128/device
    parent=$source_sys/$rel
    target=$guest_sys/$rel
    [ "$(readlink -f "$parent/drm/renderD128")" = "$(readlink -f "$source_sys/class/drm/renderD128")" ]
    [ "$(cat "$parent/drm/renderD128/dev")" = 226:128 ]
    [ "$(readlink -f "$parent/subsystem")" = "$source_sys/bus/platform" ]
    grep -qx DRIVER=sgpu "$parent/uevent"
    umask 022
    mkdir -p "$guest_sys/bus/platform"
    chmod 755 "$guest_sys/bus" "$guest_sys/bus/platform"
    ln -s ../../../../bus/platform "$target/subsystem"
    grep -E '^(DRIVER|OF_FULLNAME|OF_COMPATIBLE_N|OF_COMPATIBLE_[0-9]+|MODALIAS)=' "$parent/uevent" >"$target/uevent"
    grep -qx DRIVER=sgpu "$target/uevent"
    grep -Eq '^(OF_FULLNAME=.+|MODALIAS=.+:.+)' "$target/uevent"
    grep -Eq '^(OF_COMPATIBLE_0=.+|MODALIAS=.+:.+)' "$target/uevent"
    chmod 444 "$target/uevent"
)
# Registered Android server, running as the same non-root identity as Pantheon.
# The shared endpoint is one filesystem socket in this session's private tmpfs.
FE_GPU=0
# Keep mount failures visible even before the guest supervisor can write a log.
session_log="$D/logs/session-inner.log"
[ ! -L "$session_log" ] || exit 3
echo "OE_SESSION RADV 1.8 OneOS requested=$ONEOS_GPU" >"$session_log"
node_step(){ echo "OE_GPU $*" >>"$session_log"; }
if [ "$ONEOS_GPU" = virgl ]; then
    if [ -f "$LSTAGE/fe-libs" ] && [ ! -L "$LSTAGE/fe-libs" ]; then
        libs=$(cat "$LSTAGE/fe-libs")
        (cd "$R/run/user/12000" && exec "$LSTAGE/oe-start" "$libs") </dev/null >"$D/logs/virgl.log" 2>&1 &
        BRIDGE=$!
        n=0
        while [ "$n" -lt 50 ] && kill -0 "$BRIDGE" 2>/dev/null; do
            if [ -S "$R/run/user/12000/virgl" ]; then FE_GPU=1; break; fi
            sleep 0.1
            n=$((n+1))
        done
    fi
    [ "$FE_GPU" = 1 ] || say "GPU endpoint unavailable, testing llvmpipe"
fi
# The private guest already has /run and /dev. Supply no host session bus.
dbid=$(cat /proc/sys/kernel/random/uuid | tr -d '-')
[ "$(printf %s "$dbid" | wc -c)" -eq 32 ] || exit 3
printf '%s\n' "$dbid" > "$R/run/oe-machine-id"
chmod 444 "$R/run/oe-machine-id"
[ -f "$R/etc/machine-id" ] && [ ! -L "$R/etc/machine-id" ] || exit 3
"$BB" mount --bind "$R/run/oe-machine-id" "$R/etc/machine-id"
if [ "$ONEOS_GPU" = radeonsi ] || [ "$ONEOS_GPU" = zink ] || [ "$ONEOS_GPU" = zink2 ]; then
    node_step "checking SGPU host identity 226:128"
    [ -c /dev/dri/renderD128 ] && grep -qx DRIVER=sgpu /sys/class/drm/renderD128/device/uevent || exit 3
    # libdrm identifies render fds through sysfs before amdgpu initialization.
    # Only export the verified render object's metadata, never the full device tree.
    sgpu_src=/sys/dev/char/226:128/device/drm/renderD128
    sgpu_dst="$R/sys/dev/char/226:128/device/drm/renderD128"
    [ "$(cat "$sgpu_src/dev")" = 226:128 ] || exit 3
    [ "$(readlink -f "$sgpu_src")" = "$(readlink -f /sys/class/drm/renderD128)" ] || exit 3
    (umask 022; mkdir -p "$sgpu_dst" "$R/dev/dri")
    node_step "binding SGPU render metadata read-only"
    "$BB" mount --bind "$sgpu_src" "$sgpu_dst"
    "$BB" mount -o remount,bind,ro,nosuid,nodev,noexec "$sgpu_src" "$sgpu_dst"
    [ "$(cat "$sgpu_dst/dev")" = 226:128 ] || exit 3
    node_step "binding renderD128"
    : > "$R/dev/dri/renderD128"
    "$BB" mount --bind /dev/dri/renderD128 "$R/dev/dri/renderD128"
    [ -c "$R/dev/dri/renderD128" ] || exit 3
    node_step "SGPU metadata and device mounted"
    FE_GPU=2
fi
if [ "$ONEOS_GPU" = zink ] || [ "$ONEOS_GPU" = zink2 ]; then
    node_step "checking SGPU platform metadata"
    stage_sgpu_platform /sys "$R/sys"
    node_step "SGPU platform subsystem and uevent staged"
    case "$ONEOS_GPU" in
        zink2) payload=radv2.payload; node_step "RADV 2.0.0 27c7d7c + Mesa 26.1 Zink" ;;
        zink) payload=radv.payload; node_step "RADV 1.9.5 1fb017b + Mesa 26.1 Zink (1.6 fallback)" ;;
    esac
    mkdir "$R/tmp/radv"
    chmod 755 "$R/tmp/radv"
    "$BB" tar -xzf "$LSTAGE/$payload" -C "$R/tmp/radv" || exit 3
    chmod 644 "$R/tmp/radv/"*
    chmod 755 "$R/tmp/radv/"stage* "$R/tmp/radv/live"
    FE_GPU=3
fi
# Some Samsung overlay mounts deny copy-up to UID 12000 despite matching
# merged ownership. Never chmod, move or shadow /home/pantheon. If unwritable,
# offer a private directory on the same verified ext4 persistence volume.
prepare_alternate_home() (
    set -eu
    volume=$STAGE/persist
    [ -d "$volume" ] && [ ! -L "$volume" ] || exit 1
    grep -q " $volume ext4 rw," /proc/mounts || exit 1
    grep -q " $R overlay rw," /proc/mounts || exit 1
    [ -f "$volume/image.id" ] && [ ! -L "$volume/image.id" ] || exit 1
    [ "$(cat "$volume/image.id")" = "$(cat "$STAGE/rootfs.id")" ] || exit 1
    alt=$volume/fe-home-12000
    [ ! -L "$alt" ] || exit 1
    if [ ! -e "$alt" ]; then
        mkdir -m 700 "$alt" || exit 1
        chown 12000:12000 "$alt" || exit 1
    fi
    [ -d "$alt" ] && [ "$(stat -c %u:%g:%a "$alt")" = 12000:12000:700 ] || exit 1
    mkdir "$R/run/fe-home" || exit 1
    "$BB" mount --bind "$alt" "$R/run/fe-home" || exit 1
    "$BB" mount -o remount,bind,nosuid,nodev "$alt" "$R/run/fe-home" || {
        "$BB" umount "$R/run/fe-home" || exit 1
        exit 1
    }
)
if [ -d "$STAGE/persist/fe-home-12000" ] || ! "$BB" chroot "$R" /usr/bin/setpriv --reuid=12000 --regid=12000 --clear-groups --no-new-privs \
    /usr/bin/python3 -I -B -c 'import tempfile,os
with tempfile.NamedTemporaryFile(dir="/home/pantheon",prefix=".oe-check-") as f:
    f.write(b"home")
    f.flush()
    os.fsync(f.fileno())' 2>/dev/null; then
    if prepare_alternate_home; then
        echo 'OE_HOME private ext4 fallback mounted' >>"$session_log"
    else
        echo 'OE_HOME private ext4 fallback unavailable' >>"$session_log"
    fi
fi
[ "$n" -lt 50 ] || exit 3
snapshot
echo "OE_NET handoff=$net wlan=$link bluetooth=$bt" >>"$session_log"
last_radios="$link/$bt"
# INSERT_RADIO
# Only the root-side code sees the host sysfs. No Android keys or control sockets.
radio_start() (
    set -eu
    base=$R/run/fe-radio
    dir=$R/tmp/fe-radio
    mkdir -m 755 "$base" "$dir" || exit 1
    mkdir -m 700 "$base/private" || exit 1
    "$BB" tar -xzf "$LSTAGE/radio.payload" -C "$dir" || exit 1
    chmod 755 "$dir" "$dir"/busybox "$dir"/btattach "$dir"/bluetoothd "$dir"/wpa_supplicant "$dir"/ip "$dir"/lease.py
    chmod 644 "$dir"/wireless.py
    cat > "$OE/applications/io.oneelementary.Wireless.desktop" <<'DESKTOP'
[Desktop Entry]
Type=Application
Name=Wi-Fi & Bluetooth
Icon=network-wireless
Exec=/usr/bin/python3 -I -B /tmp/fe-radio/wireless.py
Categories=Settings;Network;
Terminal=false
DESKTOP
    chmod 644 "$OE/applications/io.oneelementary.Wireless.desktop"
    if [ "$net" = offline ]; then
        [ -f "$R/etc/resolv.conf" ] && [ ! -L "$R/etc/resolv.conf" ] || exit 1
        : > "$OE/resolver"
        chmod 644 "$OE/resolver"
        "$BB" mount --bind "$OE/resolver" "$R/etc/resolv.conf" || exit 1
    fi
    exec "$BB" chroot "$R" /usr/bin/setpriv --no-new-privs --clear-groups \
        --bounding-set=-all,+net_admin,+net_raw,+net_bind_service,+chown,+dac_override,+setgid,+setuid \
        /usr/bin/env -i PATH=/usr/sbin:/usr/bin:/bin HOME=/ LANG=C \
        /usr/bin/python3 -I -S -B /tmp/fe-radio/server.py
)
radio_interfaces(){
    base=$R/run/fe-radio
    [ -d "$base/private" ] || return 0
    wlan=unavailable
    if [ "$net" = wifi ] || [ "$net" = offline ]; then
        if [ -d /sys/class/net/wlan0/wireless ] || [ -e /sys/class/net/wlan0/phy80211 ]; then
            if [ "$link" = up ]; then
                wlan=shared
            elif ! pidof wpa_supplicant >/dev/null 2>&1; then
                wlan=wifi
            fi
        fi
    fi
    transport=absent
    # Prefer the kernel interface. Only offer Samsung H4 on a matching idle
    # controller with a configured address and kernel HCI UART support.
    if [ "$bt" != blocked ] && ! pidof com.android.bluetooth >/dev/null 2>&1 &&
       ! pidof bluetoothd >/dev/null 2>&1; then
        if [ -d /sys/class/bluetooth/hci0 ] && [ ! -d /sys/class/bluetooth/hci1 ]; then
            transport=hci
        elif [ -c /dev/scsc_h4_0 ] && [ ! -L /dev/scsc_h4_0 ] &&
             [ -d /sys/module/hci_uart ] && [ -d /sys/module/scsc_bt ] &&
             grep -Eq '^(0x)?[[:xdigit:]]{12}$' /sys/module/scsc_bt/parameters/bluetooth_address &&
             ! grep -Eq '^(0x)?0+$' /sys/module/scsc_bt/parameters/bluetooth_address; then
            if [ ! -e "$base/private/h4" ]; then
                : > "$base/private/h4"
                "$BB" mount --bind /dev/scsc_h4_0 "$base/private/h4" || true
            fi
            if [ -c "$base/private/h4" ]; then transport=h4; fi
        fi
    fi
    printf '%s %s\n' "$wlan" "$transport" >"$base/host.new" || return 0
    mv -f "$base/host.new" "$base/host" || return 0
    if [ "$last_interfaces" != "$wlan/$transport" ]; then
        echo "OE_NET Linux interfaces wlan0=$wlan bluetooth=$transport" >>"$session_log"
        last_interfaces="$wlan/$transport"
    fi
}
radio_stop(){
    [ -n "${RADIO_PID:-}" ] && [ -d "$R/run/fe-radio/private" ] || return 0
    (set -C; : > "$R/run/fe-radio/stop") 2>/dev/null || return 0
    count_radio=0
    while kill -0 "$RADIO_PID" 2>/dev/null && [ "$count_radio" -lt 30 ]; do
        sleep .1
        count_radio=$((count_radio+1))
    done
    RADIO_PID=
}
last_interfaces=
radio_start >>"$session_log" 2>&1 &
RADIO_PID=$!
n_radio=0
while [ ! -d "$R/run/fe-radio/private" ] && [ "$n_radio" -lt 20 ]; do sleep .05; n_radio=$((n_radio+1)); done
radio_interfaces
# The FIFO lives under a root-owned tmpfs directory. Its name cannot be
# redirected by a guest, and the reader sees only headerless PCM.
if "$BB" mkfifo -m 600 "$OE/playback" && chown 12000:12000 "$OE/playback"; then
    CLASSPATH="$LSTAGE/fe-audio.dex" /system/bin/app_process /system/bin FEAudio \
        <"$OE/playback" >>"$session_log" 2>&1 &
else
    echo "OE_AUDIO no session FIFO" >>"$session_log"
fi
X400_HZ=$ONEOS_HZ
export X400_HZ X400_NOFD=1
# The optional keyboard must advertise Q..P, Enter, A and S in its low word.
# The guest rechecks the full alphabet on the actual read-only descriptor.
exec 5</dev/null
for dev in /sys/class/input/event*; do
    bits=$(cat "$dev/device/capabilities/key" 2>/dev/null || true)
    case "$bits" in *[dDfF][37bBfF][fF][fF]????) ;; *) continue;; esac
    node=/dev/input/$(basename "$dev")
    [ -c "$node" ] && [ ! -L "$node" ] || continue
    if command exec 5<"$node"; then break; fi
done
$BB chroot "$R" /bin/sh /tmp/session-inner.sh "$FE_GPU" "$ONEOS_HZ" "$net" 3<"$INPUT_TOUCH" 4<"$INPUT_PEN" >>"$D/logs/session-inner.log" 2>&1 &
DESK=$!
exec 5<&-
n=0
while [ "$n" -lt 120 ]; do
    kill -0 "$DESK" 2>/dev/null || exit 3
    if [ -f "$D/fb/fb.bin" ] && [ ! -L "$D/fb/fb.bin" ]; then
        gen=$($BB od -A n -t u8 -j 32 -N 8 "$D/fb/fb.bin" | tr -d ' \r\n')
        case "$gen" in ''|*[!0-9]*) ;; *) [ "$gen" -gt 0 ] && break;; esac
    fi
    sleep 1
    n=$((n+1))
done
[ "$n" -lt 120 ] || exit 3
"$LSTAGE/display.sh" "$LSTAGE" "$D/fb/fb.bin" "$DISPLAY_WIDTH" "$DISPLAY_HEIGHT" --power > "$D/logs/display.log" 2>&1 &
PRESENTER=$!
# S10 FE. Read a fresh post counter from our private presenter log.
# Surface submission alone is insufficient to establish physical visibility.
power_tick=0; shown=0; last=0; stale=0; boot=0; blank=0
while kill -0 "$DESK" 2>/dev/null; do
    power_tick=$(((power_tick + 1) % 10))
    if [ "$power_tick" = 1 ]; then
        snapshot
        radio_interfaces
        if [ "$last_radios" != "$link/$bt" ]; then
            echo "OE_NET wlan=$link bluetooth=$bt" >>"$session_log"
            last_radios="$link/$bt"
        fi
    fi
    if [ -e "$STAGE/data/oneos_rec_stop" ]; then
        (set -C; : > "$R/run/user/12000/stop") 2>/dev/null || true
        exit 0
    fi
    kill -0 "$SF_PID" 2>/dev/null || { say "SurfaceFlinger exited"; exit 3; }
    kill -0 "$PRESENTER" 2>/dev/null || { say "Presenter exited"; exit 3; }
    pulse=$("$BB" tail -n 10 "$D/logs/display.log" | "$BB" awk '/^X520_POST [0-9]+ [01]$/ {v=$2 ":" $3} END{print v}')
    count=${pulse%:*}
    case "$count" in ''|*[!0-9]*) count=0;; esac
    stale=$((stale+1))
    if [ "$count" -gt "$last" ]; then
        stale=0; last=$count
        if [ "${pulse#*:}" = 1 ]; then
            blank=0
            if [ "$shown" = 0 ] && [ -f "$R/run/user/12000/desktop-online" ]; then
                echo "[UI Activator] Home activated! (oneos-linux x520 desktop)" >> /data/local/tmp/ui_activator.log
                shown=1
            fi
        else
            blank=$((blank+1))
        fi
    fi
    [ "$stale" -lt 16 ] || { say "No surface posts"; exit 3; }
    if [ "$shown" = 1 ]; then
        [ "$blank" -lt 8 ] || { say "Blank framebuffer"; exit 3; }
        [ -f "$R/run/user/12000/desktop-online" ] || [ -f "$R/run/user/12000/oneos_return" ] || exit 3
    else
        boot=$((boot+1))
        [ "$boot" -lt 145 ] || { say "No usable desktop"; exit 3; }
    fi
    sleep 1
done
wait "$DESK" || exit 3
radio_stop
# Relay only after a clean guest exit. The app has no access to the Android data tree.
notify_oneos(){
    dir=$STAGE/data
    [ -d "$dir" ] && [ ! -L "$dir" ] || return 1
    for part in user 0 com.fahadali.oneos.guest files; do
        dir="$dir/$part"
        [ ! -L "$dir" ] || return 1
        if [ ! -d "$dir" ]; then mkdir -m 700 "$dir" || return 1; fi
    done
    req="$dir/oneos_return"
    [ ! -L "$req" ] && [ ! -e "$req" ] || return 1
    (umask 077; set -C; printf 'app\n' > "$req") || return 1
    say "Switch to One UI requested via the OneOS watcher"
}
rt="$R/run/user/12000"
if [ -f "$rt/returned" ] && [ ! -L "$rt/returned" ] &&
   [ -f "$rt/oneos_return" ] && [ ! -L "$rt/oneos_return" ] &&
   [ ! -e "$STAGE/data/oneos_rec_stop" ]; then
    if notify_oneos; then
        n=0
        while [ "$n" -lt 12 ] && [ ! -e "$STAGE/data/oneos_rec_stop" ]; do
            sleep 1
            n=$((n+1))
        done
        # The upstream watcher consumes the token before starting its return
        # script. Do not start a second recovery while the first is running.
        if [ ! -e "$req" ]; then
            say "OneOS watcher consumed the app request"
            trap - EXIT
        elif [ ! -e "$STAGE/data/oneos_rec_stop" ]; then
            say "No watcher acknowledgement, requesting the standard exit fallback"
            # Retract only our unconsumed request so a late watcher cannot re-read it.
            if [ ! -L "$req" ] && [ -f "$req" ] && ! rm "$req"; then
                if [ ! -e "$req" ]; then trap - EXIT; fi
            fi
        fi
    fi
fi
exit 0
