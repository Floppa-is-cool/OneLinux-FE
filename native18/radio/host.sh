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
