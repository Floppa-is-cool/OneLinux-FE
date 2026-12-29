#!/bin/sh
set -eu
export XDG_SESSION_TYPE=x11 XDG_CURRENT_DESKTOP=Pantheon DESKTOP_SESSION=pantheon
export XDG_CONFIG_DIRS=/etc/xdg XDG_DATA_DIRS=/run/one-elementary:/usr/local/share:/usr/share:$HOME/.local/share/flatpak/exports/share
export GDK_BACKEND=x11 LP_NUM_THREADS=3
if [ "$GALLIUM_DRIVER" = virpipe ] || [ "$GALLIUM_DRIVER" = radeonsi ] || [ "$GALLIUM_DRIVER" = zink ]; then export GSK_RENDERER=gl; else export GSK_RENDERER=cairo; fi
export NO_AT_BRIDGE=1 GTK_A11Y=none GIO_USE_VFS=local
export DBUS_SYSTEM_BUS_ADDRESS="unix:path=$XDG_RUNTIME_DIR/system-bus"
exec /usr/bin/python3 /tmp/fe-desktop.py
