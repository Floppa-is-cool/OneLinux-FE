"""Fault injection only, no root, switches, signals, real mounts or Android processes."""
import os,subprocess as sp,tempfile, time
from pathlib import Path
assert os.geteuid()!=0
source=Path('stage/guest_start.sh').read_text()
trap=source[source.index('return_if_needed(){'):source.index('_CALLER_GPU=')]
watch=source[source.index('# S10 FE. Read a fresh post counter'):]
assert 'nsenter -t 1' in trap and 'ONEOS_RETURN_MODE=inplace' in trap
for case,ready,returns in [
 ('ack',True,0),('late',True,0),('lost',True,1),('link',True,1),
 ('presenter-died',False,1),('sf-died',False,1),('desk-died',False,1),
 ('no-frames',False,1),('stale',True,1),('blank',True,1),
 ('no-desktop',False,1),('manual',True,0),('clean-exit',True,1),('before-start',False,1)]:
 with tempfile.TemporaryDirectory() as d:
  w=Path(d);rt=w/'rootfs/run/user/12000'
  rt.mkdir(parents=True)
  (w/'data/logs').mkdir(parents=True)
  if case!='no-desktop':(rt/'desktop-online').touch()
  dest=w/'data/user/0/com.fahadali.oneos.guest/files/oneos_return'
  if case in ('ack','late','lost','link'):
   (rt/'oneos_return').write_bytes(b'app\n')
   (rt/'returned').touch()
   (rt/'stop').touch()  # supervisor requests stop before writing returned
   if case=='link':(w/'data/user').symlink_to(w)
  (w/'return_to_oneui.sh').touch(mode=0o700)
  # This is the only program given to the BB variable. It records the request, never executes it.
  mock=w/'record'
  mock.write_text("""#!/bin/sh
case "$1" in
nsenter) echo "$*" >> "$STAGE/request";;
tail|awk) exec "$@";;
*) exit 7;;
esac
""")
  mock.chmod(0o700)
  script=r'''
R=$STAGE/rootfs
D=$STAGE/data
BB=$STAGE/record
DESK=desk;PRESENTER=presenter;SF_PID=sf
snapshot(){ :; }
say(){ echo "$*"; }
kill(){
 [ "$case" != "$2-died" ] || return 1
 if [ "$finish" = yes ] && [ "$tick" -ge 5 ] && [ "$2" = desk ];then return 1;fi
 return 0
}
wait(){ [ "$finish" = yes ]; }
produce(){
 local ink=1
 if [ "$case" = no-frames ];then : > "$D/logs/display.log";return;fi
 if [ "$case" = stale ] && [ "$tick" -gt 1 ];then return;fi
 if [ "$case" = blank ] && [ "$tick" -gt 1 ];then ink=0;fi
 echo "X520_POST $tick $ink" > "$D/logs/display.log"
}
sleep(){
 tick=$((tick+1))
 if [ "$tick" = 6 ] && { [ "$case" = ack ] || [ "$case" = late ]; }; then
    mv "$D/user/0/com.fahadali.oneos.guest/files/oneos_return" "$D/consumed"
    if [ "$case" = ack ]; then touch "$D/oneos_rec_stop"; fi
 fi
 [ "$tick" -lt 151 ] || exit 99
 if [ "$case" = manual ] && [ "$tick" = 8 ];then touch "$D/oneos_rec_stop";fi
 produce
}
case "$case" in clean-exit|ack|late|lost|link) finish=yes;; *) finish=no;; esac
tick=1;produce
'''
  script+=trap+'\nset -eu\n[ "$case" != before-start ] || exit 3\n'+watch.replace('/data/local/tmp/ui_activator.log','"$STAGE"/active')
  p=sp.run(['sh','-c',script],env={'PATH':'/usr/bin:/bin','STAGE':d,'case':case},capture_output=True,timeout=10)
  assert p.returncode==(0 if case in ('manual','clean-exit','ack','late','lost','link') else 3),(case,p)
  assert (w/'active').exists()==ready,(case,p)
  assert (rt/'stop').exists()
  # The mock runs in the background. Opening the request log and writing it
  # are separate operations, so wait for the full recorded line.
  content=''
  for _ in range(300):
   if (w/'request').exists():content=(w/'request').read_text()
   if not returns or content.endswith('\n'):break
   time.sleep(.01)
  assert content.count('return_to_oneui.sh')==returns,(case,p,content)
  if case in ('ack','late'):assert (w/'data/consumed').read_bytes()==b'app\n'
  if case in ('lost','link'):assert not dest.exists()
  if case=='link':assert not (w/'0').exists()
  print('PASS',case,'ready',ready,'mock return requests',returns)
