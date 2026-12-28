"""Non-root ARM64 smoke test inside a disposable PRoot guest only."""
import os,subprocess as sp,time,re,sys,struct,secrets
from pathlib import Path
assert os.getuid()!=0 and Path('/tmp/test-only').exists()
run=Path('/run/user/12000')
os.environ.update(DISPLAY=':49',XAUTHORITY=str(run/'auth'),XDG_RUNTIME_DIR=str(run),GSK_RENDERER='cairo',GDK_BACKEND='x11',GALLIUM_DRIVER='llvmpipe',LIBGL_ALWAYS_SOFTWARE='1',XDG_CURRENT_DESKTOP='Pantheon',NO_AT_BRIDGE='1',GTK_A11Y='none',DBUS_SYSTEM_BUS_ADDRESS='unix:path='+str(run/'system-bus'))
if len(sys.argv)==1:
    fields=(b'',b'49',b'MIT-MAGIC-COOKIE-1',secrets.token_bytes(16))
    with (run/'auth').open('xb') as f:f.write(bytes([255,255])+b''.join(struct.pack('>H',len(b))+b for b in fields))
    x=sp.Popen(['/opt/fe/bin/Xvfb',':49','-screen','0','1280x800x24','-nolisten','tcp','-noreset','-auth',str(run/'auth'),'-extension','MIT-SHM'])
    try:
        for i in range(90):
            if Path('/tmp/.X11-unix/X49').is_socket():break
            time.sleep(.5)
        sys.exit(sp.call(['dbus-run-session','--','/usr/bin/python3',__file__,'apps']))
    finally:x.terminate();x.wait(12)
children=[]
def start(*args):
    p=sp.Popen(args);children.append(p);return p
try:
    start('dbus-daemon','--config-file=/usr/local/lib/bus.conf','--nofork','--nopidfile')
    for i in range(90):
        if (run/'system-bus').is_socket():break
        time.sleep(.2)
    start('/usr/bin/python3','/usr/local/lib/accounts.py')
    start('/usr/bin/python3','/usr/local/lib/registration.py')
    for group in [('terminal','settings','calendar'),('tasks','mail','photos'),('appcenter','installer')]:
        apps={name:start('io.elementary.'+name) if name!='installer' else start('/usr/bin/python3','-I','-B','/tmp/install-flatpak-apps') for name in group}
        end=time.monotonic()+80
        while apps and time.monotonic()<end:
            tree=sp.check_output(['xwininfo','-root','-tree'],text=True,timeout=25)
            for name in list(apps):
                label='Install elementary Apps' if name=='installer' else 'io.elementary.'+name
                matches=[l for l in tree.splitlines() if label.lower() in l.lower() and re.search(r'\b[1-9]\d{2,}x[1-9]\d{2,}[+-]',l)]
                if matches:
                    print('MAPPED',name,matches[0].strip(),flush=True)
                    del apps[name]
            time.sleep(.8)
        for name,p in apps.items():print('UNCONFIRMED',name,p.poll(),flush=True)
finally:
    for p in reversed(children):
        if p.poll() is None:p.terminate()
