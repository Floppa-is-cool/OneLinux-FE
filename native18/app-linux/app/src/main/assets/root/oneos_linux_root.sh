#!/system/bin/sh
# SPDX-License-Identifier: Apache-2.0
# OneOS Linux Android app root helper.
# All arguments and stdin payloads are strictly allowlisted; no arbitrary shell execution.
set -eu

STAGE=/data/local/tmp/oneos
LSTAGE="$STAGE/linux"
ROOTFS="$STAGE/rootfs"
LOGDIR="$STAGE/data/x400/logs"

BB=""
for c in /data/adb/ksu/bin/busybox /data/adb/ap/bin/busybox /data/adb/magisk/busybox; do
    [ -x "$c" ] && { BB=$c; break; }
done

die() { echo "ERROR: $*" >&2; exit 1; }

is_mounted() {
    grep -q " $ROOTFS " /proc/mounts 2>/dev/null
}

detect_fstype() {
    f=$1
    [ -f "$f" ] || { echo "none"; return 0; }
    if [ -n "$BB" ]; then
        magic=$($BB od -A n -t x1 -j 1024 -N 4 "$f" 2>/dev/null | tr -d ' \n')
        if [ "$magic" = "e2e1f5e0" ]; then
            echo "erofs"; return 0
        fi
        extm=$($BB od -A n -t x1 -j 1080 -N 2 "$f" 2>/dev/null | tr -d ' \n')
        if [ "$extm" = "53ef" ]; then
            echo "ext4"; return 0
        fi
    fi
    echo "unknown"
}

validate_user_env_line() {
    line=$1
    case "$line" in
        ''|'#'*) return 0 ;;
        *[!A-Za-z0-9_=.-]*) die "disallowed characters in user.env line: $line" ;;
    esac
    key=${line%%=*}
    val=${line#*=}
    [ "$key" != "$line" ] || die "expected KEY=VALUE: $line"
    case "$key" in
        ONEOS_SHARE|X400_SHARE)
            case "$val" in 0) ;; *) die "invalid $key=$val" ;; esac ;;
        ONEOS_DE|X400_DE)
            case "$val" in pantheon) ;; *) die "invalid $key=$val" ;; esac ;;
        ONEOS_PLASMA_MOBILE|X400_PLASMA_MOBILE)
            case "$val" in 0|1) ;; *) die "invalid $key=$val" ;; esac ;;
        ONEOS_HZ|X400_HZ)
            case "$val" in 60|90) ;; *) die "invalid $key=$val" ;; esac ;;
        ONEOS_GPU|X400_GPU)
            case "$val" in sw|virgl) ;; *) die "invalid $key=$val" ;; esac ;;
        ONEOS_THERMAL_CAP|X400_THERMAL_CAP)
            case "$val" in 0|70|75|78|82|85) ;; *) die "invalid $key=$val" ;; esac ;;
        ONEOS_LOCKSCREEN)
            case "$val" in 0|1) ;; *) die "invalid ONEOS_LOCKSCREEN=$val" ;; esac ;;
        *)
            die "unknown key in user.env: $key" ;;
    esac
}

# X520 compatibility. No other model or pre-existing ROM stage may be modified.
[ "$(id -u)" = 0 ] || die "Owner-approved root required"
[ "$(getenforce)" = Enforcing ] || die "SELinux must be Enforcing"
[ "$(getprop ro.product.model)" = SM-X520 ] &&
[ "$(getprop ro.build.fingerprint)" = 'samsung/gts10fewifieea/gts10fewifi:17/CP2A.260605.016/X520XXUBDZJA_OXMBDZJA:user/release-keys' ] &&
[ "$(getprop ro.build.version.security_patch)" = 2026-09-05 ] &&
[ "$(getprop ro.build.version.oneui)" = 90000 ] &&
[ "$(getprop ro.product.cpu.abi)" = arm64-v8a ] || die "Requires SM-X520 X520XXUBDZJA"
CACHE=/data/user/0/com.oneos.linux.x520.nativeport/cache
INDEX=d8372773f805e14790e7fffbcf4e55b0bdc0c12e42fd86f3e424dced5db5ba81
IMAGE=416d7de54cb42915e3d6ecfe3f41f25e0efe2f36fb5d30bc3edefb45fb5d4f11
BASE16=790e24cb40c49b87b67c05e54b8519362b6f18c9a2dedf316c7f13c7f0313dd1
BASE17=cee24c2debc70139425c9344df59ff80a5ec60071fe2611328b1fb690fd0e36a
digest(){ sha256sum "$1" | awk '{print $1}'; }
own_stage(){
    [ -d "$STAGE" ] && [ ! -L "$STAGE" ] &&
    [ "$(stat -c %u:%a "$STAGE")" = 0:700 ] &&
    [ -f "$STAGE/x520.sha256" ] && [ ! -L "$STAGE/x520.sha256" ] &&
    [ "$(digest "$STAGE/x520.sha256")" = "$INDEX" ] || die "Another or incomplete OneOS installation exists. Preserved."
}
verify_files(){
    [ "$(digest "$1/x520.sha256")" = "$INDEX" ] || die "Invalid stage manifest"
    (cd "$1" && "$BB" sha256sum -c x520.sha256 >/dev/null) || die "Damaged stage"
}
verify_install(){
    verify_files "$STAGE"
    [ ! -L "$STAGE/system.raw" ] && [ "$(digest "$STAGE/system.raw")" = "$IMAGE" ] || die "Image verification failed"
    [ "$(cat "$STAGE/rootfs.distro")" = elementary ] || die "Other guest"
}
# Pinned, in-place script update for this family's shared ARM64 base.
# Never source the installed manifests or scripts. Keep all mutable user data in place.
present(){ [ -e "$1" ] || [ -L "$1" ]; }
regular(){ [ -f "$1" ] && [ ! -L "$1" ]; }
plain_dir(){ [ -d "$1" ] && [ ! -L "$1" ]; }
stage_idle(){
    [ -x "$BB" ] || die "Root manager BusyBox unavailable."
    [ "$(getprop init.svc.zygote)" = running ] && [ "$(getprop init.svc.surfaceflinger)" = running ] &&
    [ "$(getenforce)" = Enforcing ] || die "One UI must be running with SELinux Enforcing."
    for table in /proc/1/mountinfo /proc/self/mountinfo; do
        info=$(cat "$table") || die "Cannot check mounts."
        case "$info" in ''|*"$STAGE"*) die "OneOS mount active or uncertain. Preserved.";; esac
    done
    loops=$("$BB" losetup -a) || die "Cannot check active loops."
    case "$loops" in *"$STAGE"*|*system.raw*|*persist.img*) die "Possible active image. Preserved.";; esac
}
check_private(){
    plain_dir "$1" || die "Unexpected folder or symbolic link. Preserved."
    meta=$(stat -c %u:%a "$1") || die "Cannot check owner and permissions."
    [ "$meta" = 0:700 ] || die "Unexpected folder owner or mode ($meta). Preserved."
}
validate_layout(){
    check_private "$STAGE"
    regular "$STAGE/x520.sha256" || die "Existing folder has no regular X520 manifest. It may belong to another project. Preserved."
    [ "$(stat -c %s "$STAGE/x520.sha256")" -le 16384 ] || die "Invalid manifest length. Preserved."
    old=$(digest "$STAGE/x520.sha256")
    case "$old" in
        7efcda043c7ccd32a317b1b49ee32549b3f6eeab6464b54bbbf10acc6c9c95f9) series=11 ;;
        34a32c603ce93420318e666e53d042716d2bdc5d5deae610bc330731230bd78a) series=12 ;;
        f9b8f2d90301c7b8e16f5a18576e1f39c39394b6b6a1b4b81d33bcb7645d9625) series=13 ;;
        c00ca76afae95ca8a22095e3c1349410d4c982a7a6562487a27312ddbbef96ef) series=15 ;;
        6747731e153e8ff22dc9fc6d35d5e5ff29980f682eda408f9168ea72e48c5016) series=16 ;;
        3e5d5999fbba822afc925125d7cf0c1253cb5aa54280bc34b8c715ad059cc264) series=17 ;;
        882fb5680bd40b8ad862d43f9d24a387e350c2ac6c4759f2d28a0ac5be42ab24) series=171 ;;
        271204c439f1e999a16e7dca276b85d859969784d2b8b17b4fad96797b1a7041) series=180 ;;
        17b5db2c9a77931188e4784fb78dd068bdf424806ea83c87463a3c7350ba9a83) series=190 ;;
        "$INDEX") series=current ;;
        *) die "Unrecognized installation (manifest $(echo "$old" | cut -c1-12)). Preserved." ;;
    esac
    plain_dir "$LSTAGE" && plain_dir "$LSTAGE/session" || die "Missing or linked Linux directory. Preserved."
    for n in system.raw rootfs.id rootfs.distro persist.img linux/user.env; do
        if present "$STAGE/$n"; then regular "$STAGE/$n" || die "Unsafe $n. Preserved."; fi
    done
    if present "$STAGE/rootfs.distro"; then
        [ "$(stat -c %s "$STAGE/rootfs.distro")" -le 32 ] &&
        [ "$(cat "$STAGE/rootfs.distro")" = elementary ] || die "Different Linux system. Preserved."
    fi
    if present "$STAGE/system.raw"; then
        [ -f "$STAGE/rootfs.distro" ] || die "Missing image metadata. Preserved."
        installed_image=$(digest "$STAGE/system.raw")
        case "$installed_image:$(stat -c %s "$STAGE/system.raw")" in
            "$IMAGE":577974272|"$BASE16":410271744|"$BASE17":539049984) ;;
            *) die "Linux image changed. Preserved." ;;
        esac
    fi
}
# The table below is generated from the three known manifests at build time.
# Fields are path, old 09-11, old 12 and current SHA-256. No untrusted input.
entries(){
    while read -r item h11 h12 h13 h15 h16 h17 h171 h180 h190 target; do
        case "$series" in 11) original=$h11;; 12) original=$h12;; 13) original=$h13;; 15) original=$h15;; 16) original=$h16;; 17) original=$h17;; 171) original=$h171;; 180) original=$h180;; 190) original=$h190;; current) original=$target;; esac
        path=$STAGE/$item
        "$1"
    done <<'TABLE'
OneOSBootStatus.dex c05da59d3c9e36279271150d4f02bec68edd35441b54f02818b1bc6035e9f7ff c05da59d3c9e36279271150d4f02bec68edd35441b54f02818b1bc6035e9f7ff c05da59d3c9e36279271150d4f02bec68edd35441b54f02818b1bc6035e9f7ff c05da59d3c9e36279271150d4f02bec68edd35441b54f02818b1bc6035e9f7ff c05da59d3c9e36279271150d4f02bec68edd35441b54f02818b1bc6035e9f7ff c05da59d3c9e36279271150d4f02bec68edd35441b54f02818b1bc6035e9f7ff c05da59d3c9e36279271150d4f02bec68edd35441b54f02818b1bc6035e9f7ff c05da59d3c9e36279271150d4f02bec68edd35441b54f02818b1bc6035e9f7ff c05da59d3c9e36279271150d4f02bec68edd35441b54f02818b1bc6035e9f7ff c05da59d3c9e36279271150d4f02bec68edd35441b54f02818b1bc6035e9f7ff
OneOSEdmStub.dex 881d37f374324d3a7a7e1a57eab2813285efd85b6c893773f19dff0b0143e616 881d37f374324d3a7a7e1a57eab2813285efd85b6c893773f19dff0b0143e616 881d37f374324d3a7a7e1a57eab2813285efd85b6c893773f19dff0b0143e616 881d37f374324d3a7a7e1a57eab2813285efd85b6c893773f19dff0b0143e616 881d37f374324d3a7a7e1a57eab2813285efd85b6c893773f19dff0b0143e616 881d37f374324d3a7a7e1a57eab2813285efd85b6c893773f19dff0b0143e616 881d37f374324d3a7a7e1a57eab2813285efd85b6c893773f19dff0b0143e616 881d37f374324d3a7a7e1a57eab2813285efd85b6c893773f19dff0b0143e616 881d37f374324d3a7a7e1a57eab2813285efd85b6c893773f19dff0b0143e616 881d37f374324d3a7a7e1a57eab2813285efd85b6c893773f19dff0b0143e616
OneOSOverlayDimen.dex 906d8f70b0620d3c4d6c8ec5513ea24013a24fbb0f65dd9ca7c9bbb97da23781 906d8f70b0620d3c4d6c8ec5513ea24013a24fbb0f65dd9ca7c9bbb97da23781 906d8f70b0620d3c4d6c8ec5513ea24013a24fbb0f65dd9ca7c9bbb97da23781 906d8f70b0620d3c4d6c8ec5513ea24013a24fbb0f65dd9ca7c9bbb97da23781 906d8f70b0620d3c4d6c8ec5513ea24013a24fbb0f65dd9ca7c9bbb97da23781 906d8f70b0620d3c4d6c8ec5513ea24013a24fbb0f65dd9ca7c9bbb97da23781 906d8f70b0620d3c4d6c8ec5513ea24013a24fbb0f65dd9ca7c9bbb97da23781 906d8f70b0620d3c4d6c8ec5513ea24013a24fbb0f65dd9ca7c9bbb97da23781 906d8f70b0620d3c4d6c8ec5513ea24013a24fbb0f65dd9ca7c9bbb97da23781 906d8f70b0620d3c4d6c8ec5513ea24013a24fbb0f65dd9ca7c9bbb97da23781
boot_status.sh cc66d8be7e1bb0a7af8b5e92a0f06dd19ba12654dbf395a801983e3bba7f2668 cc66d8be7e1bb0a7af8b5e92a0f06dd19ba12654dbf395a801983e3bba7f2668 cc66d8be7e1bb0a7af8b5e92a0f06dd19ba12654dbf395a801983e3bba7f2668 cc66d8be7e1bb0a7af8b5e92a0f06dd19ba12654dbf395a801983e3bba7f2668 cc66d8be7e1bb0a7af8b5e92a0f06dd19ba12654dbf395a801983e3bba7f2668 cc66d8be7e1bb0a7af8b5e92a0f06dd19ba12654dbf395a801983e3bba7f2668 cc66d8be7e1bb0a7af8b5e92a0f06dd19ba12654dbf395a801983e3bba7f2668 cc66d8be7e1bb0a7af8b5e92a0f06dd19ba12654dbf395a801983e3bba7f2668 cc66d8be7e1bb0a7af8b5e92a0f06dd19ba12654dbf395a801983e3bba7f2668 cc66d8be7e1bb0a7af8b5e92a0f06dd19ba12654dbf395a801983e3bba7f2668
bridges.sh 8b5991726556b856bc018df9eba1e876d98ce5daeb58b3c0e2a9f8298778a9c3 8b5991726556b856bc018df9eba1e876d98ce5daeb58b3c0e2a9f8298778a9c3 8b5991726556b856bc018df9eba1e876d98ce5daeb58b3c0e2a9f8298778a9c3 8b5991726556b856bc018df9eba1e876d98ce5daeb58b3c0e2a9f8298778a9c3 8b5991726556b856bc018df9eba1e876d98ce5daeb58b3c0e2a9f8298778a9c3 8b5991726556b856bc018df9eba1e876d98ce5daeb58b3c0e2a9f8298778a9c3 8b5991726556b856bc018df9eba1e876d98ce5daeb58b3c0e2a9f8298778a9c3 8b5991726556b856bc018df9eba1e876d98ce5daeb58b3c0e2a9f8298778a9c3 8b5991726556b856bc018df9eba1e876d98ce5daeb58b3c0e2a9f8298778a9c3 8b5991726556b856bc018df9eba1e876d98ce5daeb58b3c0e2a9f8298778a9c3
check_host_apex.sh e8459985126df6acd546ad885ff9fe3e07b760ece937aecf39c2eb6833216665 e8459985126df6acd546ad885ff9fe3e07b760ece937aecf39c2eb6833216665 e8459985126df6acd546ad885ff9fe3e07b760ece937aecf39c2eb6833216665 e8459985126df6acd546ad885ff9fe3e07b760ece937aecf39c2eb6833216665 e8459985126df6acd546ad885ff9fe3e07b760ece937aecf39c2eb6833216665 e8459985126df6acd546ad885ff9fe3e07b760ece937aecf39c2eb6833216665 e8459985126df6acd546ad885ff9fe3e07b760ece937aecf39c2eb6833216665 e8459985126df6acd546ad885ff9fe3e07b760ece937aecf39c2eb6833216665 e8459985126df6acd546ad885ff9fe3e07b760ece937aecf39c2eb6833216665 e8459985126df6acd546ad885ff9fe3e07b760ece937aecf39c2eb6833216665
fold8_coloros.sh 007b6e05b85189072597a431460349ca8fd923606e78a8969ba71c89afca834e 007b6e05b85189072597a431460349ca8fd923606e78a8969ba71c89afca834e 007b6e05b85189072597a431460349ca8fd923606e78a8969ba71c89afca834e 007b6e05b85189072597a431460349ca8fd923606e78a8969ba71c89afca834e 007b6e05b85189072597a431460349ca8fd923606e78a8969ba71c89afca834e 007b6e05b85189072597a431460349ca8fd923606e78a8969ba71c89afca834e 007b6e05b85189072597a431460349ca8fd923606e78a8969ba71c89afca834e 007b6e05b85189072597a431460349ca8fd923606e78a8969ba71c89afca834e 007b6e05b85189072597a431460349ca8fd923606e78a8969ba71c89afca834e 007b6e05b85189072597a431460349ca8fd923606e78a8969ba71c89afca834e
fold8_pixel.sh 3bcbf2de8fb4fc19510fb1219fe1a412c1a87fda50253c30dff76fe28a739468 3bcbf2de8fb4fc19510fb1219fe1a412c1a87fda50253c30dff76fe28a739468 3bcbf2de8fb4fc19510fb1219fe1a412c1a87fda50253c30dff76fe28a739468 3bcbf2de8fb4fc19510fb1219fe1a412c1a87fda50253c30dff76fe28a739468 3bcbf2de8fb4fc19510fb1219fe1a412c1a87fda50253c30dff76fe28a739468 3bcbf2de8fb4fc19510fb1219fe1a412c1a87fda50253c30dff76fe28a739468 3bcbf2de8fb4fc19510fb1219fe1a412c1a87fda50253c30dff76fe28a739468 3bcbf2de8fb4fc19510fb1219fe1a412c1a87fda50253c30dff76fe28a739468 3bcbf2de8fb4fc19510fb1219fe1a412c1a87fda50253c30dff76fe28a739468 3bcbf2de8fb4fc19510fb1219fe1a412c1a87fda50253c30dff76fe28a739468
guards.txt 25ef01452899067273e7fb1e0dabf68718ddeb40b16b4eac26a8839776ededec 25ef01452899067273e7fb1e0dabf68718ddeb40b16b4eac26a8839776ededec 25ef01452899067273e7fb1e0dabf68718ddeb40b16b4eac26a8839776ededec 25ef01452899067273e7fb1e0dabf68718ddeb40b16b4eac26a8839776ededec 25ef01452899067273e7fb1e0dabf68718ddeb40b16b4eac26a8839776ededec 25ef01452899067273e7fb1e0dabf68718ddeb40b16b4eac26a8839776ededec 25ef01452899067273e7fb1e0dabf68718ddeb40b16b4eac26a8839776ededec 25ef01452899067273e7fb1e0dabf68718ddeb40b16b4eac26a8839776ededec 25ef01452899067273e7fb1e0dabf68718ddeb40b16b4eac26a8839776ededec 25ef01452899067273e7fb1e0dabf68718ddeb40b16b4eac26a8839776ededec
guest_google.sh 9295c609e766be97852b5fb5348cd7f5b360fc51d4fa8d86eb2abbfdb326c06f 9295c609e766be97852b5fb5348cd7f5b360fc51d4fa8d86eb2abbfdb326c06f 9295c609e766be97852b5fb5348cd7f5b360fc51d4fa8d86eb2abbfdb326c06f 9295c609e766be97852b5fb5348cd7f5b360fc51d4fa8d86eb2abbfdb326c06f 9295c609e766be97852b5fb5348cd7f5b360fc51d4fa8d86eb2abbfdb326c06f 9295c609e766be97852b5fb5348cd7f5b360fc51d4fa8d86eb2abbfdb326c06f 9295c609e766be97852b5fb5348cd7f5b360fc51d4fa8d86eb2abbfdb326c06f 9295c609e766be97852b5fb5348cd7f5b360fc51d4fa8d86eb2abbfdb326c06f 9295c609e766be97852b5fb5348cd7f5b360fc51d4fa8d86eb2abbfdb326c06f 9295c609e766be97852b5fb5348cd7f5b360fc51d4fa8d86eb2abbfdb326c06f
guest_prepare.sh 9512053f2b57328a1fb435e18dd65cfe445fc5dfb6e2654f7065d19e123591d5 9512053f2b57328a1fb435e18dd65cfe445fc5dfb6e2654f7065d19e123591d5 9512053f2b57328a1fb435e18dd65cfe445fc5dfb6e2654f7065d19e123591d5 9512053f2b57328a1fb435e18dd65cfe445fc5dfb6e2654f7065d19e123591d5 9512053f2b57328a1fb435e18dd65cfe445fc5dfb6e2654f7065d19e123591d5 9512053f2b57328a1fb435e18dd65cfe445fc5dfb6e2654f7065d19e123591d5 9512053f2b57328a1fb435e18dd65cfe445fc5dfb6e2654f7065d19e123591d5 9512053f2b57328a1fb435e18dd65cfe445fc5dfb6e2654f7065d19e123591d5 9512053f2b57328a1fb435e18dd65cfe445fc5dfb6e2654f7065d19e123591d5 9512053f2b57328a1fb435e18dd65cfe445fc5dfb6e2654f7065d19e123591d5
guest_props.sh 5c644262ffc5cca9036690494a51b56e212a766aa5d2b03d3bf4bcfde9467a6d 5c644262ffc5cca9036690494a51b56e212a766aa5d2b03d3bf4bcfde9467a6d 5c644262ffc5cca9036690494a51b56e212a766aa5d2b03d3bf4bcfde9467a6d 5c644262ffc5cca9036690494a51b56e212a766aa5d2b03d3bf4bcfde9467a6d 5c644262ffc5cca9036690494a51b56e212a766aa5d2b03d3bf4bcfde9467a6d 5c644262ffc5cca9036690494a51b56e212a766aa5d2b03d3bf4bcfde9467a6d 5c644262ffc5cca9036690494a51b56e212a766aa5d2b03d3bf4bcfde9467a6d 5c644262ffc5cca9036690494a51b56e212a766aa5d2b03d3bf4bcfde9467a6d 5c644262ffc5cca9036690494a51b56e212a766aa5d2b03d3bf4bcfde9467a6d 5c644262ffc5cca9036690494a51b56e212a766aa5d2b03d3bf4bcfde9467a6d
guest_runtime.sh ff58255ae9b98ca4a01a912449765bf42e52fccc00c042c701d0f780ac48f914 ff58255ae9b98ca4a01a912449765bf42e52fccc00c042c701d0f780ac48f914 ff58255ae9b98ca4a01a912449765bf42e52fccc00c042c701d0f780ac48f914 ff58255ae9b98ca4a01a912449765bf42e52fccc00c042c701d0f780ac48f914 ff58255ae9b98ca4a01a912449765bf42e52fccc00c042c701d0f780ac48f914 ff58255ae9b98ca4a01a912449765bf42e52fccc00c042c701d0f780ac48f914 ff58255ae9b98ca4a01a912449765bf42e52fccc00c042c701d0f780ac48f914 ff58255ae9b98ca4a01a912449765bf42e52fccc00c042c701d0f780ac48f914 ff58255ae9b98ca4a01a912449765bf42e52fccc00c042c701d0f780ac48f914 ff58255ae9b98ca4a01a912449765bf42e52fccc00c042c701d0f780ac48f914
guest_start.sh fe9c230b70c317a6cd9b534154e511615b807ca072894e779dce8d0881017150 a2ec3363f705a835ecc26b85ac77d8b0bf8b2f972646ae89113aa0f7ba407199 2621e84234a2d3f53bb3ea72ba5cabb89c51dcb33f77a174725b4de0c831eb0d bcd391eab6b19b724e35632951ad06d76ec05a777482c62ca347850716929b50 31d27d3c977d473b82d0e76053c29a072a60e2f561c08b76ead69bb04d31e02d 648d0a17d3754f03060fbabd3af657dcca8400ac6ecbd5409c6aa7edf4e9ad00 648d0a17d3754f03060fbabd3af657dcca8400ac6ecbd5409c6aa7edf4e9ad00 9b5715a7e2bdab1e041180b5c37ea4c04b197208060fe5bdeb9b90b79cf6416c 9199cc3c17da966c32996db1ec8fb4a264059b5d74ca441a60aaacac07d9b52c 9199cc3c17da966c32996db1ec8fb4a264059b5d74ca441a60aaacac07d9b52c
libsec-ril-patch.sh 5691b1c82e561d3ac0cd72f5691e4e5fbfa5e3637bb0d7055577b1637edbdbb0 5691b1c82e561d3ac0cd72f5691e4e5fbfa5e3637bb0d7055577b1637edbdbb0 5691b1c82e561d3ac0cd72f5691e4e5fbfa5e3637bb0d7055577b1637edbdbb0 5691b1c82e561d3ac0cd72f5691e4e5fbfa5e3637bb0d7055577b1637edbdbb0 5691b1c82e561d3ac0cd72f5691e4e5fbfa5e3637bb0d7055577b1637edbdbb0 5691b1c82e561d3ac0cd72f5691e4e5fbfa5e3637bb0d7055577b1637edbdbb0 5691b1c82e561d3ac0cd72f5691e4e5fbfa5e3637bb0d7055577b1637edbdbb0 5691b1c82e561d3ac0cd72f5691e4e5fbfa5e3637bb0d7055577b1637edbdbb0 5691b1c82e561d3ac0cd72f5691e4e5fbfa5e3637bb0d7055577b1637edbdbb0 5691b1c82e561d3ac0cd72f5691e4e5fbfa5e3637bb0d7055577b1637edbdbb0
linux/BUILD.stamp 24d228a34d6616b22896463262d43fba1a29a4e83c993b7074aa06179dadf79c 0cb77452dd66a4000cf268222381d48efacd630af357126568d28167cd518720 c93716e782b4111c13be0e34262905411bebb664c3d86b7d00b6ef9b4e6cb2a7 b38dea2497622b7d3cf922d09577ab54f63ec0216fc205885cbd420318103f2a 62a7bb91abf602469ba9a95f38e054f4f739c9d2f59a8024005384ded0697821 6e9b6755affeb5937de5769109c3784a4ab81ff84e170c269b4ab2a99d2eb1e7 6e9b6755affeb5937de5769109c3784a4ab81ff84e170c269b4ab2a99d2eb1e7 49e6056bde6a71ad2f805c2a0a805a2004c0f5d34b78b1e36c8ae57f73e34be5 49e6056bde6a71ad2f805c2a0a805a2004c0f5d34b78b1e36c8ae57f73e34be5 49e6056bde6a71ad2f805c2a0a805a2004c0f5d34b78b1e36c8ae57f73e34be5
linux/appcenter.flatpakrepo - - - - - - - b2506bbdcc69ee92a1b9fd59b57e01117866d276344b9386f768d6031f96e609 b2506bbdcc69ee92a1b9fd59b57e01117866d276344b9386f768d6031f96e609 b2506bbdcc69ee92a1b9fd59b57e01117866d276344b9386f768d6031f96e609
linux/box-blur.frag - - - - 0f235afb014661304e8ad36bcacb63cedd461297a9d42f70b47ec07819f0a67b 0f235afb014661304e8ad36bcacb63cedd461297a9d42f70b47ec07819f0a67b 0f235afb014661304e8ad36bcacb63cedd461297a9d42f70b47ec07819f0a67b 0f235afb014661304e8ad36bcacb63cedd461297a9d42f70b47ec07819f0a67b 0f235afb014661304e8ad36bcacb63cedd461297a9d42f70b47ec07819f0a67b 0f235afb014661304e8ad36bcacb63cedd461297a9d42f70b47ec07819f0a67b
linux/device.env b2338da86fd89f97c5be55ad239555ff38a11f1d0ba96e4ac34678412570ae11 b2338da86fd89f97c5be55ad239555ff38a11f1d0ba96e4ac34678412570ae11 b2338da86fd89f97c5be55ad239555ff38a11f1d0ba96e4ac34678412570ae11 b2338da86fd89f97c5be55ad239555ff38a11f1d0ba96e4ac34678412570ae11 b2338da86fd89f97c5be55ad239555ff38a11f1d0ba96e4ac34678412570ae11 b2338da86fd89f97c5be55ad239555ff38a11f1d0ba96e4ac34678412570ae11 b2338da86fd89f97c5be55ad239555ff38a11f1d0ba96e4ac34678412570ae11 b2338da86fd89f97c5be55ad239555ff38a11f1d0ba96e4ac34678412570ae11 b2338da86fd89f97c5be55ad239555ff38a11f1d0ba96e4ac34678412570ae11 b2338da86fd89f97c5be55ad239555ff38a11f1d0ba96e4ac34678412570ae11
linux/display.sh 69e48d1b9193137bb63e13894cbeba2ae585b44c37f269a1abf0f8741609a47b 69e48d1b9193137bb63e13894cbeba2ae585b44c37f269a1abf0f8741609a47b 69e48d1b9193137bb63e13894cbeba2ae585b44c37f269a1abf0f8741609a47b 69e48d1b9193137bb63e13894cbeba2ae585b44c37f269a1abf0f8741609a47b 69e48d1b9193137bb63e13894cbeba2ae585b44c37f269a1abf0f8741609a47b 69e48d1b9193137bb63e13894cbeba2ae585b44c37f269a1abf0f8741609a47b 69e48d1b9193137bb63e13894cbeba2ae585b44c37f269a1abf0f8741609a47b 69e48d1b9193137bb63e13894cbeba2ae585b44c37f269a1abf0f8741609a47b 69e48d1b9193137bb63e13894cbeba2ae585b44c37f269a1abf0f8741609a47b 69e48d1b9193137bb63e13894cbeba2ae585b44c37f269a1abf0f8741609a47b
linux/distro.env 6fe0e25ebf9d9dc46f1986c1b4f8550526ed8f2edf0ba82ae438c05a9757e661 6fe0e25ebf9d9dc46f1986c1b4f8550526ed8f2edf0ba82ae438c05a9757e661 6fe0e25ebf9d9dc46f1986c1b4f8550526ed8f2edf0ba82ae438c05a9757e661 6fe0e25ebf9d9dc46f1986c1b4f8550526ed8f2edf0ba82ae438c05a9757e661 6fe0e25ebf9d9dc46f1986c1b4f8550526ed8f2edf0ba82ae438c05a9757e661 6fe0e25ebf9d9dc46f1986c1b4f8550526ed8f2edf0ba82ae438c05a9757e661 6fe0e25ebf9d9dc46f1986c1b4f8550526ed8f2edf0ba82ae438c05a9757e661 6fe0e25ebf9d9dc46f1986c1b4f8550526ed8f2edf0ba82ae438c05a9757e661 6fe0e25ebf9d9dc46f1986c1b4f8550526ed8f2edf0ba82ae438c05a9757e661 6fe0e25ebf9d9dc46f1986c1b4f8550526ed8f2edf0ba82ae438c05a9757e661
linux/dome.jpg - - - - d17c997038e0ad85eb4585c722abbd34fd63aba7d725cda934b812d24448db45 d17c997038e0ad85eb4585c722abbd34fd63aba7d725cda934b812d24448db45 d17c997038e0ad85eb4585c722abbd34fd63aba7d725cda934b812d24448db45 d17c997038e0ad85eb4585c722abbd34fd63aba7d725cda934b812d24448db45 d17c997038e0ad85eb4585c722abbd34fd63aba7d725cda934b812d24448db45 d17c997038e0ad85eb4585c722abbd34fd63aba7d725cda934b812d24448db45
linux/fe-desktop.py - - 49bd9a78900c7317367cb1d59d1312eeeef43371887d7dd360a24b933af5ee0e 49bd9a78900c7317367cb1d59d1312eeeef43371887d7dd360a24b933af5ee0e 6a8df3a5770f9b1503022914bdf76b5d9ade198078caf0688ff8299a5c9cce35 6a8df3a5770f9b1503022914bdf76b5d9ade198078caf0688ff8299a5c9cce35 6a8df3a5770f9b1503022914bdf76b5d9ade198078caf0688ff8299a5c9cce35 5c8c1ab9f5b48d9f04a853a76fafab07c3448932b4431349877bb7ed66002938 5c8c1ab9f5b48d9f04a853a76fafab07c3448932b4431349877bb7ed66002938 5c8c1ab9f5b48d9f04a853a76fafab07c3448932b4431349877bb7ed66002938
linux/fe-panel.py - - b91c93a987ead222c052a778015c4630b8821faf585735f187ac436b69ad7efc fe60de56477ec2531de165495bfc588bf25aefd1023ccde7b1eae502e8c5a262 f6bb1c2f55e35e2a8a0a1983ce0606b575c4e366e2724057389ad5568fed08f6 6fde3fc6d6188495fa051c22bc3483d9f7275a35edbee9f10b65e054f475f231 6fde3fc6d6188495fa051c22bc3483d9f7275a35edbee9f10b65e054f475f231 df5b6e7d5930c6a4b475d49a824bb31a6c0b6c92239d2fff30a10802008869de df5b6e7d5930c6a4b475d49a824bb31a6c0b6c92239d2fff30a10802008869de df5b6e7d5930c6a4b475d49a824bb31a6c0b6c92239d2fff30a10802008869de
linux/fe-pantheon.sh - - 341eaaab538b2e36b2652a95439a2424d8b36e035a31f2e8239e7228a9090bc9 15c62a381b0624968fd65eee2900a83d3008948b45f8998f93d33c1f80d8bfb3 15c62a381b0624968fd65eee2900a83d3008948b45f8998f93d33c1f80d8bfb3 06d2ec7eff6f28b1eb312c7b55b7585622244fe260541940cbd6dd82c5152169 06d2ec7eff6f28b1eb312c7b55b7585622244fe260541940cbd6dd82c5152169 06d2ec7eff6f28b1eb312c7b55b7585622244fe260541940cbd6dd82c5152169 ca2cdf01cdef54cbef1be790d487aae0fa32a66edefa592d943a12323b1bc4c0 ca2cdf01cdef54cbef1be790d487aae0fa32a66edefa592d943a12323b1bc4c0
linux/fe-power.py - - - - - - - 086df646baedcb61102c302bf9fdb9d504ec2c28d6ec806e94a2351b1a2a3680 086df646baedcb61102c302bf9fdb9d504ec2c28d6ec806e94a2351b1a2a3680 086df646baedcb61102c302bf9fdb9d504ec2c28d6ec806e94a2351b1a2a3680
linux/fe-session.py - - 46dbb767fd87061b47fe260bf2cbff9048f3f22fa7170168acf1ab5119e817fb acbbbba8c67531fd8df08acefd2663c5ed8e1135d50897c1e79a2294473da072 85e295a7e3af9012316e96f66a3a6a6d7bd06bb337c04c796e06bdba24cbc441 a03dc2f99f8a49ea9dd36980cfbf2790ffe474a082ed4bfe243fa76a44b75a8a 151ccc564b2e2d09425af8f4b7d2eee74bb40e6fca515a6940633f651982ae33 74dfc7915f222eef1466d5436e0d68fc35e0ba0768cfaedef75a949224b567a9 74dfc7915f222eef1466d5436e0d68fc35e0ba0768cfaedef75a949224b567a9 74dfc7915f222eef1466d5436e0d68fc35e0ba0768cfaedef75a949224b567a9
linux/install-flatpak-apps - - - - - c44d8896176f78d08adcd8dd1ef6abdff18eac2a9d0ea2534fa673aacd8f8cbc c44d8896176f78d08adcd8dd1ef6abdff18eac2a9d0ea2534fa673aacd8f8cbc 4abb1e7d7e076ed90922e7ab6bdcbf857964ab4b91dd66f4b7264936f5081f28 4abb1e7d7e076ed90922e7ab6bdcbf857964ab4b91dd66f4b7264936f5081f28 4abb1e7d7e076ed90922e7ab6bdcbf857964ab4b91dd66f4b7264936f5081f28
linux/io.oneelementary.Home.desktop - - - - - 1c343ee0d3b4a85f019a660b726fb25f8dac2dc8b04cb72e5375b17bd8c547b6 1c343ee0d3b4a85f019a660b726fb25f8dac2dc8b04cb72e5375b17bd8c547b6 1c343ee0d3b4a85f019a660b726fb25f8dac2dc8b04cb72e5375b17bd8c547b6 1c343ee0d3b4a85f019a660b726fb25f8dac2dc8b04cb72e5375b17bd8c547b6 1c343ee0d3b4a85f019a660b726fb25f8dac2dc8b04cb72e5375b17bd8c547b6
linux/io.oneelementary.InstallApps.desktop - - - - - baa3d2e1abaff4ef2ec6b07d7e7d50362fd917b57ab7a12cca1156461a63eaf6 baa3d2e1abaff4ef2ec6b07d7e7d50362fd917b57ab7a12cca1156461a63eaf6 93cbae0d67254192f56c08d120916b17153948708e0145f037ee24fe57f519c7 93cbae0d67254192f56c08d120916b17153948708e0145f037ee24fe57f519c7 93cbae0d67254192f56c08d120916b17153948708e0145f037ee24fe57f519c7
linux/io.oneelementary.SwitchToOneUI.desktop - - - 87b508595a3f58aa2e319e6d04f04c31ed40be64fcd4de0e55010fb684608fd9 87b508595a3f58aa2e319e6d04f04c31ed40be64fcd4de0e55010fb684608fd9 87b508595a3f58aa2e319e6d04f04c31ed40be64fcd4de0e55010fb684608fd9 87b508595a3f58aa2e319e6d04f04c31ed40be64fcd4de0e55010fb684608fd9 87b508595a3f58aa2e319e6d04f04c31ed40be64fcd4de0e55010fb684608fd9 87b508595a3f58aa2e319e6d04f04c31ed40be64fcd4de0e55010fb684608fd9 87b508595a3f58aa2e319e6d04f04c31ed40be64fcd4de0e55010fb684608fd9
linux/libx400display.so a863fa2c904a4b832a751987035dc4df5c7ba06eeced38de6e525d264bce7561 1bfe6b66eae946d7c727400259e4bd021dc22f280c8dfeba4e5beba51120faad 1bfe6b66eae946d7c727400259e4bd021dc22f280c8dfeba4e5beba51120faad 1bfe6b66eae946d7c727400259e4bd021dc22f280c8dfeba4e5beba51120faad 1bfe6b66eae946d7c727400259e4bd021dc22f280c8dfeba4e5beba51120faad e83351a52d814a4e5a9eda6afc13c2cc3fceb92b51ed22836bfcf0b3cec7100d e83351a52d814a4e5a9eda6afc13c2cc3fceb92b51ed22836bfcf0b3cec7100d e83351a52d814a4e5a9eda6afc13c2cc3fceb92b51ed22836bfcf0b3cec7100d e83351a52d814a4e5a9eda6afc13c2cc3fceb92b51ed22836bfcf0b3cec7100d e83351a52d814a4e5a9eda6afc13c2cc3fceb92b51ed22836bfcf0b3cec7100d
linux/native_x540.py - - - - - - - - 3b6b1fa5ce3f86107e3adfe5e9855a6a94d16298c78cbf4af0aeba4711d9321e 87c10bfdcbd115e2bf865b0b565ddd7eba217f2ddb658b1370265089e589a9b5
linux/oe-start - - 02cec47b91d7afd2cd3af24ac3b319ef6693ac2f4f01261aa017facc1a3ee144 02cec47b91d7afd2cd3af24ac3b319ef6693ac2f4f01261aa017facc1a3ee144 02cec47b91d7afd2cd3af24ac3b319ef6693ac2f4f01261aa017facc1a3ee144 02cec47b91d7afd2cd3af24ac3b319ef6693ac2f4f01261aa017facc1a3ee144 02cec47b91d7afd2cd3af24ac3b319ef6693ac2f4f01261aa017facc1a3ee144 02cec47b91d7afd2cd3af24ac3b319ef6693ac2f4f01261aa017facc1a3ee144 02cec47b91d7afd2cd3af24ac3b319ef6693ac2f4f01261aa017facc1a3ee144 02cec47b91d7afd2cd3af24ac3b319ef6693ac2f4f01261aa017facc1a3ee144
linux/one-ui-home.png - - - 171c9bf99bdfe9fd1350d2d6e720ccd711171fa49296e8d2f49ef6560a048f26 171c9bf99bdfe9fd1350d2d6e720ccd711171fa49296e8d2f49ef6560a048f26 171c9bf99bdfe9fd1350d2d6e720ccd711171fa49296e8d2f49ef6560a048f26 171c9bf99bdfe9fd1350d2d6e720ccd711171fa49296e8d2f49ef6560a048f26 171c9bf99bdfe9fd1350d2d6e720ccd711171fa49296e8d2f49ef6560a048f26 171c9bf99bdfe9fd1350d2d6e720ccd711171fa49296e8d2f49ef6560a048f26 171c9bf99bdfe9fd1350d2d6e720ccd711171fa49296e8d2f49ef6560a048f26
linux/render_check.py - - 3896d7ab17da1b3c6a84ce87f3a1b98bf1888a1acc4c16ac57716be5fdd20123 3896d7ab17da1b3c6a84ce87f3a1b98bf1888a1acc4c16ac57716be5fdd20123 41cfb6917b125539521735209c2d0773afdb30d86232813a96f78dfb7b485f18 41cfb6917b125539521735209c2d0773afdb30d86232813a96f78dfb7b485f18 41cfb6917b125539521735209c2d0773afdb30d86232813a96f78dfb7b485f18 41cfb6917b125539521735209c2d0773afdb30d86232813a96f78dfb7b485f18 41cfb6917b125539521735209c2d0773afdb30d86232813a96f78dfb7b485f18 41cfb6917b125539521735209c2d0773afdb30d86232813a96f78dfb7b485f18
linux/rounded-corners.frag - - - - 87086b52cf82c57cb703d8f0cc7f1d9dad54489b23adbc0241b55518e3f907af 87086b52cf82c57cb703d8f0cc7f1d9dad54489b23adbc0241b55518e3f907af 87086b52cf82c57cb703d8f0cc7f1d9dad54489b23adbc0241b55518e3f907af 87086b52cf82c57cb703d8f0cc7f1d9dad54489b23adbc0241b55518e3f907af 87086b52cf82c57cb703d8f0cc7f1d9dad54489b23adbc0241b55518e3f907af 87086b52cf82c57cb703d8f0cc7f1d9dad54489b23adbc0241b55518e3f907af
linux/selector.py - - feba5dcdd7bf80e1e7c425d0dc47e7ad1fa90e48d7b5740192d9c2723a4902ce feba5dcdd7bf80e1e7c425d0dc47e7ad1fa90e48d7b5740192d9c2723a4902ce 3d1ad80a6e73777c0f24af93ff6a14b9b8c1aa54b711b19a5f5336ea1ca61d1d 3d1ad80a6e73777c0f24af93ff6a14b9b8c1aa54b711b19a5f5336ea1ca61d1d 3d1ad80a6e73777c0f24af93ff6a14b9b8c1aa54b711b19a5f5336ea1ca61d1d 3d1ad80a6e73777c0f24af93ff6a14b9b8c1aa54b711b19a5f5336ea1ca61d1d 49342a9c87b4609f55b368f2a50b6a04b09ce7115c3956830537d921cd132e57 49342a9c87b4609f55b368f2a50b6a04b09ce7115c3956830537d921cd132e57
linux/session-inner.sh bf07943aecbed788514f75f687b717ca6d9e686ff2b44a3039791507db1a6105 bf07943aecbed788514f75f687b717ca6d9e686ff2b44a3039791507db1a6105 fb559a3e09e6514c506b0d85d86a28d7b4b2218c88a3315f24f28b6c3fbc7838 fb559a3e09e6514c506b0d85d86a28d7b4b2218c88a3315f24f28b6c3fbc7838 fb559a3e09e6514c506b0d85d86a28d7b4b2218c88a3315f24f28b6c3fbc7838 fb559a3e09e6514c506b0d85d86a28d7b4b2218c88a3315f24f28b6c3fbc7838 fb559a3e09e6514c506b0d85d86a28d7b4b2218c88a3315f24f28b6c3fbc7838 fb559a3e09e6514c506b0d85d86a28d7b4b2218c88a3315f24f28b6c3fbc7838 fb559a3e09e6514c506b0d85d86a28d7b4b2218c88a3315f24f28b6c3fbc7838 fb559a3e09e6514c506b0d85d86a28d7b4b2218c88a3315f24f28b6c3fbc7838
linux/session/common.sh b4c1e5350dce6ad77d3ba7892d9fe3b05a850f6913dfade61ff6d5c7f951c51e b4c1e5350dce6ad77d3ba7892d9fe3b05a850f6913dfade61ff6d5c7f951c51e b4c1e5350dce6ad77d3ba7892d9fe3b05a850f6913dfade61ff6d5c7f951c51e b4c1e5350dce6ad77d3ba7892d9fe3b05a850f6913dfade61ff6d5c7f951c51e b4c1e5350dce6ad77d3ba7892d9fe3b05a850f6913dfade61ff6d5c7f951c51e b4c1e5350dce6ad77d3ba7892d9fe3b05a850f6913dfade61ff6d5c7f951c51e b4c1e5350dce6ad77d3ba7892d9fe3b05a850f6913dfade61ff6d5c7f951c51e b4c1e5350dce6ad77d3ba7892d9fe3b05a850f6913dfade61ff6d5c7f951c51e b4c1e5350dce6ad77d3ba7892d9fe3b05a850f6913dfade61ff6d5c7f951c51e b4c1e5350dce6ad77d3ba7892d9fe3b05a850f6913dfade61ff6d5c7f951c51e
linux/switch-oneui.py - - - 5458eb4f7df4f0eae46b05b239e9369aed76d4745a4a85533af99fe4f9311e1d 5458eb4f7df4f0eae46b05b239e9369aed76d4745a4a85533af99fe4f9311e1d 5458eb4f7df4f0eae46b05b239e9369aed76d4745a4a85533af99fe4f9311e1d 5458eb4f7df4f0eae46b05b239e9369aed76d4745a4a85533af99fe4f9311e1d 5458eb4f7df4f0eae46b05b239e9369aed76d4745a4a85533af99fe4f9311e1d 5458eb4f7df4f0eae46b05b239e9369aed76d4745a4a85533af99fe4f9311e1d 5458eb4f7df4f0eae46b05b239e9369aed76d4745a4a85533af99fe4f9311e1d
linux/x400-display.dex 619e1190329246493c875273a324d809032ed9b53f2e0b7b90065967e72f33c0 619e1190329246493c875273a324d809032ed9b53f2e0b7b90065967e72f33c0 619e1190329246493c875273a324d809032ed9b53f2e0b7b90065967e72f33c0 619e1190329246493c875273a324d809032ed9b53f2e0b7b90065967e72f33c0 619e1190329246493c875273a324d809032ed9b53f2e0b7b90065967e72f33c0 619e1190329246493c875273a324d809032ed9b53f2e0b7b90065967e72f33c0 619e1190329246493c875273a324d809032ed9b53f2e0b7b90065967e72f33c0 619e1190329246493c875273a324d809032ed9b53f2e0b7b90065967e72f33c0 619e1190329246493c875273a324d809032ed9b53f2e0b7b90065967e72f33c0 619e1190329246493c875273a324d809032ed9b53f2e0b7b90065967e72f33c0
oneos_boot_icon.png 8f4d4947aa4974a0273e2dc8c6cffce9df7f90920fc87755f893dd98e3f65548 8f4d4947aa4974a0273e2dc8c6cffce9df7f90920fc87755f893dd98e3f65548 8f4d4947aa4974a0273e2dc8c6cffce9df7f90920fc87755f893dd98e3f65548 8f4d4947aa4974a0273e2dc8c6cffce9df7f90920fc87755f893dd98e3f65548 8f4d4947aa4974a0273e2dc8c6cffce9df7f90920fc87755f893dd98e3f65548 8f4d4947aa4974a0273e2dc8c6cffce9df7f90920fc87755f893dd98e3f65548 8f4d4947aa4974a0273e2dc8c6cffce9df7f90920fc87755f893dd98e3f65548 8f4d4947aa4974a0273e2dc8c6cffce9df7f90920fc87755f893dd98e3f65548 8f4d4947aa4974a0273e2dc8c6cffce9df7f90920fc87755f893dd98e3f65548 8f4d4947aa4974a0273e2dc8c6cffce9df7f90920fc87755f893dd98e3f65548
oneos_btaudio 0063a95c7d94e62b1052dda38a491c4e30d1a5e724bd26206791a2e30a0f7368 0063a95c7d94e62b1052dda38a491c4e30d1a5e724bd26206791a2e30a0f7368 0063a95c7d94e62b1052dda38a491c4e30d1a5e724bd26206791a2e30a0f7368 0063a95c7d94e62b1052dda38a491c4e30d1a5e724bd26206791a2e30a0f7368 0063a95c7d94e62b1052dda38a491c4e30d1a5e724bd26206791a2e30a0f7368 0063a95c7d94e62b1052dda38a491c4e30d1a5e724bd26206791a2e30a0f7368 0063a95c7d94e62b1052dda38a491c4e30d1a5e724bd26206791a2e30a0f7368 0063a95c7d94e62b1052dda38a491c4e30d1a5e724bd26206791a2e30a0f7368 0063a95c7d94e62b1052dda38a491c4e30d1a5e724bd26206791a2e30a0f7368 0063a95c7d94e62b1052dda38a491c4e30d1a5e724bd26206791a2e30a0f7368
oneos_switch.sh a1dd9eaa40658be61ff8fe487c18157d2de947021dc378dde7d8ba4dbe4c46d7 a1dd9eaa40658be61ff8fe487c18157d2de947021dc378dde7d8ba4dbe4c46d7 a1dd9eaa40658be61ff8fe487c18157d2de947021dc378dde7d8ba4dbe4c46d7 a1dd9eaa40658be61ff8fe487c18157d2de947021dc378dde7d8ba4dbe4c46d7 a1dd9eaa40658be61ff8fe487c18157d2de947021dc378dde7d8ba4dbe4c46d7 a1dd9eaa40658be61ff8fe487c18157d2de947021dc378dde7d8ba4dbe4c46d7 a1dd9eaa40658be61ff8fe487c18157d2de947021dc378dde7d8ba4dbe4c46d7 a1dd9eaa40658be61ff8fe487c18157d2de947021dc378dde7d8ba4dbe4c46d7 a1dd9eaa40658be61ff8fe487c18157d2de947021dc378dde7d8ba4dbe4c46d7 a1dd9eaa40658be61ff8fe487c18157d2de947021dc378dde7d8ba4dbe4c46d7
return_to_oneui.sh b228c5b6d97ce6fc5fcafc7dfbf23ebf4e2e19817c42094d3fecece0e3e42956 b228c5b6d97ce6fc5fcafc7dfbf23ebf4e2e19817c42094d3fecece0e3e42956 b228c5b6d97ce6fc5fcafc7dfbf23ebf4e2e19817c42094d3fecece0e3e42956 b228c5b6d97ce6fc5fcafc7dfbf23ebf4e2e19817c42094d3fecece0e3e42956 b228c5b6d97ce6fc5fcafc7dfbf23ebf4e2e19817c42094d3fecece0e3e42956 b228c5b6d97ce6fc5fcafc7dfbf23ebf4e2e19817c42094d3fecece0e3e42956 b228c5b6d97ce6fc5fcafc7dfbf23ebf4e2e19817c42094d3fecece0e3e42956 b228c5b6d97ce6fc5fcafc7dfbf23ebf4e2e19817c42094d3fecece0e3e42956 b228c5b6d97ce6fc5fcafc7dfbf23ebf4e2e19817c42094d3fecece0e3e42956 b228c5b6d97ce6fc5fcafc7dfbf23ebf4e2e19817c42094d3fecece0e3e42956
services_patched.jar 2036f85962de2396cb5540f5554090a303a9746b87a52a0af0240c8046f5608d 2036f85962de2396cb5540f5554090a303a9746b87a52a0af0240c8046f5608d 2036f85962de2396cb5540f5554090a303a9746b87a52a0af0240c8046f5608d 2036f85962de2396cb5540f5554090a303a9746b87a52a0af0240c8046f5608d 2036f85962de2396cb5540f5554090a303a9746b87a52a0af0240c8046f5608d 2036f85962de2396cb5540f5554090a303a9746b87a52a0af0240c8046f5608d 2036f85962de2396cb5540f5554090a303a9746b87a52a0af0240c8046f5608d 2036f85962de2396cb5540f5554090a303a9746b87a52a0af0240c8046f5608d 2036f85962de2396cb5540f5554090a303a9746b87a52a0af0240c8046f5608d 2036f85962de2396cb5540f5554090a303a9746b87a52a0af0240c8046f5608d
zygote_exec d8096b25e63764072a8790a3a9c76c92158418923fc25a409e727feb1261e635 d8096b25e63764072a8790a3a9c76c92158418923fc25a409e727feb1261e635 d8096b25e63764072a8790a3a9c76c92158418923fc25a409e727feb1261e635 d8096b25e63764072a8790a3a9c76c92158418923fc25a409e727feb1261e635 d8096b25e63764072a8790a3a9c76c92158418923fc25a409e727feb1261e635 d8096b25e63764072a8790a3a9c76c92158418923fc25a409e727feb1261e635 d8096b25e63764072a8790a3a9c76c92158418923fc25a409e727feb1261e635 d8096b25e63764072a8790a3a9c76c92158418923fc25a409e727feb1261e635 d8096b25e63764072a8790a3a9c76c92158418923fc25a409e727feb1261e635 d8096b25e63764072a8790a3a9c76c92158418923fc25a409e727feb1261e635
TABLE
}
check_entry(){
    if present "$path"; then
        regular "$path" || die "Unexpected $item link or file type. Preserved."
        actual=$(digest "$path")
        if [ "$actual" = "$original" ]; then return 0; fi
        [ "$actual" = "$target" ] && [ "$resuming" = 1 ] || die "Unexpected $item content. Preserved."
    else
        [ "$original" = - ] || die "Missing $item. Preserved."
    fi
}
check_backup(){
    [ "$original" != "$target" ] && [ "$original" != - ] || return 0
    regular "$backup/$item" && [ "$(digest "$backup/$item")" = "$original" ] || die "Invalid backup of $item. Preserved."
}
check_layout(){
    validate_layout
    resuming=0
    # Keep one rollback snapshot for each source and target manifest pair.
    backup="$STAGE/.oe-before-$old-$INDEX"
    legacy_backup="$STAGE/.oe-before-18"
    if [ "$series" != current ] && ! present "$backup" &&
        plain_dir "$legacy_backup" && plain_dir "$legacy_backup/linux" &&
        regular "$legacy_backup/x520.sha256" &&
        [ "$(digest "$legacy_backup/x520.sha256")" = "$old" ]; then
        # Older updaters used a fixed name. Resume when that backup covers
        # every file this update replaces. Run the check in a subshell so
        # an incomplete old backup cannot suppress validation of live files.
        if (backup=$legacy_backup; check_private "$backup"; entries check_backup) >/dev/null 2>&1; then
            backup=$legacy_backup
        fi
    fi
    if [ "$series" != current ] && present "$backup"; then
        check_private "$backup"
        plain_dir "$backup/linux" && regular "$backup/x520.sha256" &&
        [ "$(digest "$backup/x520.sha256")" = "$old" ] || die "Existing backup conflicts. Preserved."
        entries check_backup
        resuming=1
    fi
    entries check_entry
}
save_original(){
    [ "$original" != "$target" ] && [ "$original" != - ] || return 0
    cp -p "$path" "$saved/$item" || die "Cannot back up $item."
    [ "$(digest "$saved/$item")" = "$original" ] || die "Backup mismatch."
}
prepare_delta(){
    [ "$original" != "$target" ] || return 0
    regular "$src/$item" && cp "$src/$item" "$delta/$item" &&
    [ "$(digest "$delta/$item")" = "$target" ] || die "Update payload failed verification for $item."
    case "$item" in *.sh|linux/oe-start) chmod 755 "$delta/$item";; *) chmod 644 "$delta/$item";; esac
}
swap_entry(){
    [ "$original" != "$target" ] || return 0
    check_entry
    "$BB" mv -fT "$delta/$item" "$path" || die "Interrupted at $item. Check again to resume."
}
inspect_stage(){
    if present /data/local/tmp/lineage_stage; then die "Other OneOS stage present. Preserved."; fi
    if ! present "$STAGE"; then echo EMPTY; return; fi
    stage_idle
    check_layout
    if [ "$series" != current ]; then echo "LEGACY-$series"
    elif [ "${installed_image:-}" = "$BASE16" ] || [ "${installed_image:-}" = "$BASE17" ]; then echo IMAGE-16
    else echo CURRENT
    fi
}
upgrade_stage(){
    [ "$#" = 3 ] || die "Missing upgrade arguments."
    src=$2
    case "$src" in "$CACHE"/stage-*) ;; *) die "Invalid cache location.";; esac
    case "${src#"$CACHE"/stage-}" in *[!0-9a-f-]*|'') die "Invalid cache name.";; esac
    plain_dir "$src" && plain_dir "$src/linux" || die "Invalid update source."
    if present /data/local/tmp/lineage_stage; then die "Other stage present."; fi
    stage_idle
    check_private "$STAGE"
    regular "$STAGE/x520.sha256" || die "No manifest."
    # Keep the open description in the shell. Pass a separate descriptor
    # explicitly so the child inherits it under Android mksh for the external flock command.
    exec 8<"$STAGE/x520.sha256"
    "$BB" flock -n 9 9<&8 || die "Update lock busy or unavailable."
    check_layout
    [ "$series" != current ] && [ "$3" = "LEGACY-$series" ] || die "Installation changed. Check again."
    umask 077
    delta=$(mktemp -d "$STAGE/.oe-update.XXXXXXXX") || die "No private work directory."
    mkdir "$delta/linux"
    regular "$src/x520.sha256" && cp "$src/x520.sha256" "$delta/x520.sha256" &&
    [ "$(digest "$delta/x520.sha256")" = "$INDEX" ] || die "Wrong target manifest."
    entries prepare_delta
    if [ "$resuming" = 0 ]; then
        saved="$delta/backup"
        mkdir -p "$saved/linux"
        cp "$STAGE/x520.sha256" "$saved/x520.sha256"
        [ "$(digest "$saved/x520.sha256")" = "$old" ] || die "Manifest changed."
        entries save_original
        ! present "$backup" || die "Backup collision."
        "$BB" mv -T "$saved" "$backup" || die "Backup failed."
    fi
    entries check_backup
    stage_idle
    [ "$(digest "$STAGE/x520.sha256")" = "$old" ] || die "Installation changed."
    entries swap_entry
    (cd "$STAGE" && "$BB" sha256sum -c "$delta/x520.sha256" >/dev/null) || die "Verification failed. Check again to resume."
    "$BB" mv -fT "$delta/x520.sha256" "$STAGE/x520.sha256" || die "Commit interrupted. Check again."
    rmdir "$delta/linux" "$delta" || true
    verify_files "$STAGE"
    echo "OK:updated"
}
case "${1:-}" in
    inspect-stage) [ "$#" = 1 ] || die "No path arguments."; inspect_stage; exit 0 ;;
    update-stage) upgrade_stage "$@"; exit 0 ;;
esac

cmd=${1:-}
case "$cmd" in
    status|install-stage) ;;
    *) own_stage ;;
esac
case "$cmd" in
    status)
        if [ -e "$STAGE" ] || [ -L "$STAGE" ]; then own_stage; fi
        model=$(getprop ro.product.model 2>/dev/null || echo unknown)
        dev_id=""
        dev_name=""
        disp_backend=""
        gpu_backend=""
        if [ -f "$LSTAGE/device.env" ]; then
            dev_id=$(sed -n 's/^DEVICE_ID=//p' "$LSTAGE/device.env" | tr -d '"' | head -n 1)
            dev_name=$(sed -n 's/^DEVICE_NAME=//p' "$LSTAGE/device.env" | tr -d '"' | head -n 1)
            disp_backend=$(sed -n 's/^DISPLAY_BACKEND=//p' "$LSTAGE/device.env" | cut -d'#' -f1 | tr -d ' "' | head -n 1)
            gpu_backend=$(sed -n 's/^GPU_BACKEND=//p' "$LSTAGE/device.env" | cut -d'#' -f1 | tr -d ' "' | head -n 1)
        fi
        distro=$(cat "$STAGE/rootfs.distro" 2>/dev/null | tr -d '\r\n' || true)
        [ -n "$distro" ] || distro=$(sed -n 's/^ONEOS_DISTRO=//p' "$LSTAGE/distro.env" 2>/dev/null | head -n 1 || true)
        [ -n "$distro" ] || distro=$(sed -n 's/^X400_DISTRO=//p' "$LSTAGE/distro.env" 2>/dev/null | head -n 1 || true)
        img_exists=0
        img_bytes=0
        img_fstype=none
        if [ -f "$STAGE/system.raw" ]; then
            img_exists=1
            img_bytes=$(stat -c '%s' "$STAGE/system.raw" 2>/dev/null || echo 0)
            img_fstype=$(detect_fstype "$STAGE/system.raw")
        fi
        img_sha=$(cat "$STAGE/rootfs.id" 2>/dev/null | tr -d '\r\n' || true)
        mounted=0
        is_mounted && mounted=1
        scripts_ok=0
        if [ -x "$STAGE/oneos_switch.sh" ] && [ -x "$STAGE/guest_prepare.sh" ] && [ -x "$STAGE/guest_start.sh" ] && \
           [ -f "$LSTAGE/session-inner.sh" ] && [ -f "$LSTAGE/device.env" ] && [ -f "$LSTAGE/session/common.sh" ]; then
            scripts_ok=1
        fi
        stamp_rev=""
        stamp_utc=""
        if [ -f "$LSTAGE/BUILD.stamp" ]; then
            stamp_rev=$(sed -n 's/^git_rev=//p' "$LSTAGE/BUILD.stamp" | head -n 1)
            stamp_utc=$(sed -n 's/^built_utc=//p' "$LSTAGE/BUILD.stamp" | head -n 1)
        fi
        free_kb=$(df -kP /data/local/tmp 2>/dev/null | tail -n 1 | awk '{print $4}' || echo 0)
        persist_exists=0
        persist_bytes=0
        if [ -f "$STAGE/persist.img" ]; then
            persist_exists=1
            persist_bytes=$(stat -c '%s' "$STAGE/persist.img" 2>/dev/null || echo 0)
        fi
        direct_rw=0
        [ -e "$LSTAGE/direct-rw" ] && direct_rw=1

        echo "root_ok=1"
        echo "model=$model"
        echo "device_id=$dev_id"
        echo "device_name=$dev_name"
        echo "display_backend=$disp_backend"
        echo "gpu_backend=$gpu_backend"
        echo "distro=$distro"
        echo "img_exists=$img_exists"
        echo "img_bytes=$img_bytes"
        echo "img_fstype=$img_fstype"
        echo "img_sha=$img_sha"
        echo "mounted=$mounted"
        echo "scripts_ok=$scripts_ok"
        echo "stamp_rev=$stamp_rev"
        echo "stamp_utc=$stamp_utc"
        echo "free_kb=$free_kb"
        echo "persist_exists=$persist_exists"
        echo "persist_bytes=$persist_bytes"
        echo "direct_rw=$direct_rw"
        if [ -f "$LSTAGE/user.env" ]; then
            while IFS= read -r l || [ -n "$l" ]; do
                case "$l" in
                    X400_*=*|ONEOS_*=*) echo "uenv_$l" ;;
                esac
            done < "$LSTAGE/user.env"
        fi
        ;;

    write-user-env)
        mkdir -p "$LSTAGE"
        tmp="$LSTAGE/user.env.tmp.$$"
        trap 'rm -f "$tmp"' EXIT
        : > "$tmp"
        while IFS= read -r line || [ -n "$line" ]; do
            line=$(printf '%s' "$line" | tr -d '\r')
            validate_user_env_line "$line"
            printf '%s\n' "$line" >> "$tmp"
        done
        chmod 644 "$tmp"
        chown 0:0 "$tmp" 2>/dev/null || true
        mv -f "$tmp" "$LSTAGE/user.env"
        trap - EXIT
        echo "OK"
        ;;

    install-stage)
        [ -x "$BB" ] || die "Missing root manager BusyBox"
        [ ! -e "$STAGE" ] && [ ! -L "$STAGE" ] && [ ! -e /data/local/tmp/lineage_stage ] || die "Existing OneOS installation preserved"
        src=${2:-}
        case "$src" in "$CACHE"/stage-*) ;; *) die "Invalid stage source";; esac
        case "${src#"$CACHE"/stage-}" in *[!0-9a-f-]*|'') die "Invalid staging ID";; esac
        [ -d "$src" ] && [ ! -L "$src" ] || die "Missing stage"
        temp=$(mktemp -d /data/local/tmp/oneos-x520.XXXXXXXX) || die "Cannot create private stage"
        mkdir -p "$temp/linux/session"
        cp "$src/x520.sha256" "$temp/x520.sha256"
        [ "$(digest "$temp/x520.sha256")" = "$INDEX" ] || die "Changed stage manifest"
        while read -r sha name; do
            [ -f "$src/$name" ] && [ ! -L "$src/$name" ] || die "Bad stage entry"
            cp "$src/$name" "$temp/$name"
            case "$name" in *.sh|linux/oe-start|zygote_exec|oneos_btaudio) chmod 755 "$temp/$name";; *) chmod 644 "$temp/$name";; esac
        done < "$temp/x520.sha256"
        verify_files "$temp"
        chmod 755 "$temp/linux" "$temp/linux/session"
        chmod 700 "$temp"
        "$BB" mv -T "$temp" "$STAGE" || die "Cannot commit stage"
        echo "OK:x520"
        ;;
    install-image|upgrade-image)
        src=${2:-}
        [ "$src" = "$CACHE/images/import_staging.raw" ] && [ ! -L "$src" ] && [ -f "$src" ] || die "Invalid image path"
        [ "${3:-}" = elementary ] && [ "${4:-}" = "$IMAGE" ] || die "Select the pinned SM-X520 elementary system.raw"
        stage_idle
        check_private "$STAGE"
        regular "$STAGE/x520.sha256" || die "No manifest."
        exec 8<"$STAGE/x520.sha256"
        "$BB" flock -n 9 9<&8 || die "Update lock busy or unavailable."
        action=$1
        check_layout
        if [ "$action" = upgrade-image ]; then
            [ "${installed_image:-}" = "$BASE16" ] || [ "${installed_image:-}" = "$BASE17" ] || die "The old image changed. Preserved."
            regular "$STAGE/rootfs.id" && [ "$(cat "$STAGE/rootfs.id")" = "$BASE16" ] ||
                die "The persistence identity is unexpected. Preserved."
        else
            ! present "$STAGE/system.raw" || die "Installed image preserved"
        fi
        verify_files "$STAGE"
        tmp=$(mktemp "$STAGE/.raw.XXXXXXXX") || die "Staging failed"
        trap 'rm -f "$tmp"' EXIT
        cp "$src" "$tmp"
        [ "$(stat -c %s "$tmp")" = 577974272 ] && [ "$(digest "$tmp")" = "$IMAGE" ] &&
        [ "$(detect_fstype "$tmp")" = erofs ] || die "Image integrity failure"
        chmod 600 "$tmp"
        stage_idle
        if [ "$action" = upgrade-image ]; then
            backup_image="$STAGE/system.pre-0.18.raw"
            if ! present "$backup_image"; then
                ln "$STAGE/system.raw" "$backup_image" || die "Cannot preserve old image"
            fi
            regular "$backup_image" && [ "$(digest "$backup_image")" = "$installed_image" ] ||
                die "Unexpected backup image. Preserved."
        else
            # This constant identifies the compatible writable-layer format.
            printf '%s\n' "$BASE16" > "$STAGE/rootfs.id"
            printf '%s\n' elementary > "$STAGE/rootfs.distro"
        fi
        "$BB" mv -fT "$tmp" "$STAGE/system.raw" || die "Cannot commit image"
        trap - EXIT
        echo "OK:erofs:$IMAGE"
        ;;
    remove-image)
        [ "$#" = 1 ] || die "No path arguments accepted"
        [ "$(getenforce)" = Enforcing ] && [ "$(getprop init.svc.zygote)" = running ] &&
            [ "$(getprop init.svc.surfaceflinger)" = running ] || die "Return to One UI first"
        [ ! -e /data/local/tmp/lineage_stage ] || die "Another stage present"
        [ -f "$STAGE/system.raw" ] && [ ! -L "$STAGE/rootfs.distro" ] || die "No installed image"
        verify_install
        for ns in /proc/1/mountinfo /proc/self/mountinfo; do
            info=$(cat "$ns") || die "Cannot check mounts"
            case "$info" in ''|*"$STAGE"*) die "Mount state uncertain or active";; esac
        done
        loops=$("$BB" losetup -a) || die "Cannot check loop devices"
        case "$loops" in *"$STAGE"*|*system.raw*) die "Image may still be attached";; esac
        rm "$STAGE/system.raw" || die "Could not remove base image"
        echo "OK:removed-image"
        ;;
    preflight|launch)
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

        is_mounted && die "a Linux session is already mounted ($ROOTFS)"
        [ -x "$STAGE/oneos_switch.sh" ] || die "missing $STAGE/oneos_switch.sh (deploy Linux scripts first)"
        [ -x "$STAGE/guest_prepare.sh" ] || die "missing $STAGE/guest_prepare.sh"
        [ -x "$STAGE/guest_start.sh" ] || die "missing $STAGE/guest_start.sh"
        [ -f "$STAGE/system.raw" ] || die "missing $STAGE/system.raw (import or download a Linux image first)"
        [ -x /data/adb/ksu/bin/resetprop ] || [ -x /data/adb/ap/bin/resetprop ] || [ -x /debug_ramdisk/resetprop ] || [ -x /sbin/resetprop ] || command -v resetprop >/dev/null || die "Root manager resetprop missing"
        if [ "$cmd" = preflight ]; then echo "OK:preflight"; exit 0; fi
        FE_DNS=${3:-none}
        case "$FE_DNS" in none) ;; *[!0-9.]*|'') die "Invalid Wi-Fi DNS";; esac
        export FE_DNS
        # Record the signed APK's verified library location while package services are running.
        # Neither the argument nor this record is sourced or evaluated as shell code.
        if grep -qx ONEOS_GPU=virgl "$LSTAGE/user.env"; then
            libdir=${2:-}
            case "$libdir" in /data/app/*/lib/arm64) ;; *) die "Missing installed bridge";; esac
            case "$libdir" in *[!A-Za-z0-9_=/~.+-]*|*..*) die "Unsafe library path";; esac
            pkg=$(cmd package path --user 0 com.oneos.linux.x520.nativeport) || die "Cannot locate application"
            [ "$pkg" = "package:${libdir%/lib/arm64}/base.apk" ] || die "Installation path mismatch"
            [ "$(digest "$libdir/liboevtest.so")" = acb4e66726ed42c86b2c6fe6d9b5f30414cafc0f779060e83b65811d3e4a369b ] &&
            [ "$(digest "$libdir/libvirglrenderer.so")" = 1ab0785ec715ad2c1e0faffedcd2f9ec1227e91edd8a81328ead220d04867a7e ] || die "VirGL library mismatch"
            record=$(mktemp "$LSTAGE/.gpu.XXXXXXXX") || die "No private GPU record"
            echo "$libdir" > "$record"
            "$BB" mv -T "$record" "$LSTAGE/fe-libs" || die "GPU record unavailable"
        fi
        mkdir -p "$STAGE/data" 
        # Detach into init's mount namespace just like OneOS upstream
        if [ -n "$BB" ]; then
            "$BB" nsenter -t 1 -m -- "$BB" setsid /system/bin/sh -c \
                "cd '$STAGE' && ONEOS_SPLASH_COMPONENT=com.oneos.linux.x520.nativeport/com.fahadali.oneos.ui.GapSplashActivity ONEOS_RETURN_MODE=inplace exec /system/bin/sh '$STAGE/oneos_switch.sh' > '$STAGE/data/takeover.log' 2>&1" \
                </dev/null >/dev/null 2>&1 &
        else
            nsenter -t 1 -m -- setsid /system/bin/sh -c \
                "cd '$STAGE' && ONEOS_SPLASH_COMPONENT=com.oneos.linux.x520.nativeport/com.fahadali.oneos.ui.GapSplashActivity ONEOS_RETURN_MODE=inplace exec /system/bin/sh '$STAGE/oneos_switch.sh' > '$STAGE/data/takeover.log' 2>&1" \
                </dev/null >/dev/null 2>&1 &
        fi
        echo "LAUNCHED"
        ;;

    read-log)
        which_log=${2:-takeover}
        target=""
        case "$which_log" in
            takeover)      target="$STAGE/data/takeover.log" ;;
            session-inner) target="$LOGDIR/session-inner.log" ;;
            kwin)          target="$LOGDIR/display.log" ;;
            gpu-choice)
                target="$LOGDIR/session-inner.log"
                [ -f "$target" ] && [ ! -L "$target" ] || { echo "No Linux session log yet"; exit 0; }
                report=$("$BB" grep -aE '^OE_GPU |^X520 GLX |^Rejected VirGL |^VirGL draw |Failed to (compile|link) GLSL|^RuntimeError: ' "$target" | "$BB" cut -c1-240 | "$BB" tail -n 25)
                echo "${report:-No renderer recorded in the last session}"
                exit 0 ;;

            fsck)          target="$STAGE/system.fsck.log" ;;
            dex)
                if [ -r "$LOGDIR/oneos-dex-session.log" ]; then
                    target="$LOGDIR/oneos-dex-session.log"
                else
                    target="$ROOTFS/tmp/oneos-dex-session.log"
                fi ;;
            privd)
                if [ -r "$LOGDIR/oneos-privd.log" ]; then
                    target="$LOGDIR/oneos-privd.log"
                else
                    target="$ROOTFS/tmp/oneos-privd.log"
                fi ;;
            *) die "unknown log key: $which_log" ;;
        esac
        if [ -r "$target" ]; then
            tail -n 400 "$target"
        else
            echo "(No data yet: $target does not exist)"
        fi
        ;;

    *) die "Unavailable on this profile" ;;
esac
