#!/bin/sh
# Invoked by the OneOS Linux chroot with pre-opened input descriptors.
set -eu
umask 077
groups=--clear-groups
# Android AID_INET for a valid handoff or a session that can join Wi-Fi. No net_admin or raw sockets.
if [ "$3" = wifi ] || [ "$3" = offline ]; then groups=--groups=3003; fi
exec /usr/bin/setpriv --reuid=12000 --regid=12000 "$groups" --no-new-privs \
 /usr/bin/env -i HOME=/home/pantheon USER=pantheon LOGNAME=pantheon LANG=C.UTF-8 \
 PATH=/usr/local/bin:/usr/bin:/bin XDG_RUNTIME_DIR=/run/user/12000 \
 FE_HZ="$2" FE_NET="$3" FE_GPU="$1" /bin/sh -c 'cd "$HOME" && exec /usr/bin/python3 -B /tmp/fe-session.py'
