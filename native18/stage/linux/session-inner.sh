#!/bin/sh
# Invoked by the OneOS Linux chroot with only the touch and pen descriptors.
set -eu
umask 077
exec /usr/bin/setpriv --reuid=12000 --regid=12000 --clear-groups --no-new-privs \
 /usr/bin/env -i HOME=/home/pantheon USER=pantheon LOGNAME=pantheon LANG=C.UTF-8 \
 PATH=/usr/local/bin:/usr/bin:/bin XDG_RUNTIME_DIR=/run/user/12000 \
 FE_GPU="${1:-0}" /bin/sh -c 'cd "$HOME" && exec /usr/bin/python3 -B /tmp/fe-session.py'
