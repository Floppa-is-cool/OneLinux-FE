"""Small Pantheon user-session manager. No root or Android service changes."""
import re, os, signal, subprocess as sp, sys, time
from pathlib import Path

run = Path(os.environ.get('XDG_RUNTIME_DIR','/run/user/12000'))

def report():
    for tool,args in [('xinput',['list','--long']),('xrandr',['--current'])]:
        with (run/tool).open('w') as f:
            sp.run([tool,*args],stdout=f,timeout=10)

def shell_hints(tree):
    # X11 versions of the Pantheon shell can map as ordinary GTK windows.
    # Limit changes to the exact shell classes and skip hidden helper windows.
    for line in tree.splitlines():
        match=re.search(r'^\s*(0x[0-9a-f]+) "io[.]elementary[.](dock|wingpanel)": \("io[.]elementary[.]\2" "[Ii]o[.]elementary[.]\2"\)\s+(\d+)x(\d+)[+-]',line)
        if not match or int(match[3])<40 or int(match[4])<10:continue
        common=['xprop','-id',match[1]]
        prop='_NET_WM_WINDOW_TYPE'
        old=sp.check_output(common+[prop],text=True,timeout=20)
        if prop+'_DOCK' not in old:
            sp.run(common+['-f',prop,'32a','-set',prop,prop+'_DOCK'],check=True,timeout=20)
        print('Shell window',match[2],old.strip(),sp.check_output(common+[prop],text=True,timeout=20).strip(),flush=True)

def session():
    children=[]
    wm=None
    def spawn(*args):
        p=sp.Popen(args,stdin=sp.DEVNULL)
        children.append(p)
        return p
    def halt(*_):
        raise SystemExit(0)
    for sig in (signal.SIGINT,signal.SIGTERM,signal.SIGHUP):
        signal.signal(sig,halt)
    try:
        # A separate bus scoped to this guest, with no privileged activation.
        bus=spawn('dbus-daemon','--config-file=/usr/local/lib/bus.conf','--nofork','--nopidfile')
        for _ in range(100):
            if (run/'system-bus').is_socket(): break
            if bus.poll() is not None: raise RuntimeError('private bus failed')
            time.sleep(.1)
        else: raise RuntimeError('private bus timeout')
        account=spawn('/usr/bin/python3','/usr/local/lib/accounts.py')
        registration=spawn('/usr/bin/python3','/usr/local/lib/registration.py')
        for _ in range(250):
            if (run/'accounts-ready').is_file() and (run/'registration-ready').is_file(): break
            if account.poll() is not None: raise RuntimeError('accounts init failed')
            time.sleep(.1)
        else: raise RuntimeError('accounts timeout')
        power=spawn('/usr/bin/python3','/tmp/fe-power.py')
        for _ in range(50):
            if power.poll() is not None: raise RuntimeError('guest UPower exited')
            if sp.run(['dbus-send','--system','--print-reply','--dest=org.freedesktop.UPower','/org/freedesktop/UPower','org.freedesktop.UPower.GetDisplayDevice'],stdout=sp.DEVNULL,stderr=sp.DEVNULL,timeout=10).returncode==0: break
            time.sleep(.2)
        else: raise RuntimeError('guest UPower timeout')
        for service in ('keyboard','sound'):
            spawn('/usr/libexec/gsd-'+service)
        # Delay ancillary services until the shell has mapped both surfaces.
        # Portal activates on demand over D-Bus.
        # Set native background defaults for Gala. Never write the user's preferences.
        import shutil
        schemas=run/'background'
        schemas.mkdir(mode=0o700)
        for xml in ('org.gnome.desktop.background.gschema.xml','org.gnome.desktop.enums.xml','io.elementary.desktop.wingpanel.power.gschema.xml'):
            shutil.copyfile('/usr/share/glib-2.0/schemas/'+xml,schemas/xml)
        (schemas/'99-oe.gschema.override').write_text("""[org.gnome.desktop.background]
picture-uri='file:///run/one-elementary/dome.jpg'
picture-uri-dark='file:///run/one-elementary/dome.jpg'
picture-options='zoom'
primary-color='#263950'

[io.elementary.desktop.wingpanel.power]
show-percentage=true
""")
        sp.run(['glib-compile-schemas','--strict',str(schemas)],check=True,timeout=12)
        wm=spawn('env','-u','DBUS_SYSTEM_BUS_ADDRESS','GSETTINGS_SCHEMA_DIR='+str(schemas),'NO_AT_BRIDGE=1' ,'gala','--x11','--sm-disable')
        deadline=time.monotonic()+170
        while not (run/'stop').exists():
            if bus.poll() is not None or wm.poll() is not None:
                raise RuntimeError('WM or guest bus exited')
            if not (run/'ready').exists():
                result=sp.check_output(['xprop','-root','_NET_SUPPORTING_WM_CHECK'],text=True,timeout=20)
                tree=sp.check_output(['xwininfo','-root','-tree'],text=True,timeout=20)
                panels=all(any('io.elementary.'+app in line and
                      re.search(r'\b[1-9]\d+x[1-9]\d+[-+]',line) and '10x10+' not in line and ' 1x1+' not in line
                      for line in tree.splitlines()) for app in ('wingpanel','dock'))
                if 'window id' in result and panels:
                    shell_hints(tree)
                    spawn('io.elementary.settings-daemon')
                    spawn('/usr/libexec/gsd-xsettings')
                    print('X11 window manager ready',flush=True)
                    spawn('/usr/bin/python3','-B','/tmp/fe-panel.py')
                    (run/'ready').touch()
                elif time.monotonic()>deadline: raise RuntimeError('WM timeout')
            for p in children:
                if p.poll() is not None and not hasattr(p,'reported'):
                    print('Service exited',p.args,p.returncode,flush=True)
                    p.reported=True
            time.sleep(.5)
    finally:
        for p in reversed(children):
            if p.poll() is None:
                # Gala 8.6.2's SIGTERM cleanup crashed in the emulated X11 session.
                # Interrupt only the compositor we launched after the user requests exit.
                p.send_signal(signal.SIGINT if p is wm else signal.SIGTERM)
            try: p.wait(timeout=2)
            except sp.TimeoutExpired:
                p.kill()
                p.wait()
            print('Stopped',p.args[-1],p.returncode,flush=True)

if __name__=='__main__':
    if len(sys.argv)>1: session()
    else:
        sp.run(['xdpyinfo'],check=True,stdout=sp.DEVNULL,timeout=10)
        report()
        os.execvp('dbus-run-session',['dbus-run-session','--','/usr/bin/python3',__file__,'inner'])
