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
