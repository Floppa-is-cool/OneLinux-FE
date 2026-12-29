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
