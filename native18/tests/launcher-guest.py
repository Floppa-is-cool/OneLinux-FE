"""Runs only in the host-side ARM64 X11 test on the mock-input process."""
from pathlib import Path
import os,time,subprocess as sp
r=Path('/run/user/12000')
(r/'input-ready').touch()
while not (r/'test-launch').exists():
    if (r/'stop').exists():raise SystemExit(0)
    time.sleep(.5)
import gi
from gi.repository import Gio
os.environ.update(XDG_DATA_DIRS='/run/one-elementary:/usr/local/share:/usr/share',XDG_CURRENT_DESKTOP='Pantheon')
name='io.oneelementary.SwitchToOneUI.desktop'
app=Gio.DesktopAppInfo.new(name)
assert app and app.should_show() and app.get_name()=='Switch to One UI'
assert any(a.get_id()==name for a in Gio.AppInfo.get_all())
print('PASS ARM64 Pantheon GIO discovered Switch to One UI',flush=True)
def x(*args):
    return sp.run(['xdotool',*args],capture_output=True,timeout=25,text=True).stdout.strip()
def window(visible):
    deadline=time.monotonic()+95
    while time.monotonic()<deadline:
        found=x('search','--onlyvisible','--name','^Switch to One UI$')
        if bool(found)==visible:return found.splitlines()[0] if visible else None
        time.sleep(.5)
    raise RuntimeError('window state timeout '+str(visible))
os.environ['DBUS_SYSTEM_BUS_ADDRESS']='unix:path='+str(r/'system-bus')
output=sp.check_output(['dbus-send','--system','--print-reply','--dest=org.freedesktop.UPower','/org/freedesktop/UPower/devices/DisplayDevice','org.freedesktop.DBus.Properties.Get','string:org.freedesktop.UPower.Device','string:Percentage'],text=True,timeout=20)
assert 'double 63' in output,output
print('PASS UPower 63% fixture via private system bus',flush=True)
def panel_tree():
    return [l.strip() for l in sp.check_output(['xwininfo','-root','-tree'],text=True,timeout=20).splitlines() if 'wingpanel' in l.lower()]
print('Before panel click',panel_tree(),flush=True)
x('mousemove','50','15','sleep','0.3','click','1')
time.sleep(20)
(r/'inspect-menu').touch()
time.sleep(6)
print('After panel click',panel_tree(),flush=True)
x('key','Escape')
uid=os.getuid()
home=Path.home()
assert home==Path('/home/pantheon') and home.stat().st_uid==uid
assert all((home/name).is_dir() for name in ('Documents','Downloads','Pictures','Music','Videos'))
assert 'XDG_DOCUMENTS_DIR="$HOME/Documents"' in (home/'.config/user-dirs.dirs').read_text()
assert Gio.DesktopAppInfo.new('io.oneelementary.Home.desktop').should_show()
for name in ('calendar','code','appcenter','monitor','mail','photos','tasks'):
    entry=Gio.DesktopAppInfo.new('io.elementary.'+name+'.desktop')
    assert entry is not None, name
print('PASS private Home, XDG folders, and seven native elementary app entries',flush=True)
for command,title in [('io.elementary.code','Code'),('io.elementary.monitor','Monitor')]:
    p=sp.Popen([command])
    try:
        until=time.monotonic()+80
        while not x('search','--onlyvisible','--class',command.replace('.', '[.]')):
            if p.poll() is not None or time.monotonic()>=until:
                print('FAIL window',title,p.poll(),flush=True);break
            time.sleep(.6)
        else: print('PASS opened '+title,flush=True)
    finally:
        if p.poll() is None:p.terminate()
        try:p.wait(5)
        except sp.TimeoutExpired:p.kill();p.wait()
for confirm in (False,True):
    print("Launching via Gio",flush=True)
    assert app.launch([],None)
    w=window(True)
    print('Confirmation mapped',w,flush=True)
    time.sleep(2)
    # Mutter exposes a second 1x1 frame proxy under the same title.
    w=x('getactivewindow')
    assert x('getwindowname',w)=='Switch to One UI'
    if not confirm:
        x('key','Escape')
        window(False)
        assert not (r/'stop').exists() and not (r/'oneos_return').exists()
        print('PASS Escape kept the desktop running',flush=True)
    else:
        size=dict(line.split('=',1) for line in x('getwindowgeometry','--shell',w).splitlines() if '=' in line)
        print('Confirming',size,flush=True)
        x('mousemove','--window',w,str(int(size['WIDTH'])*3//4),str(int(size['HEIGHT'])-23),'click','1')
        for _ in range(60):
            if (r/'oneos_return').exists():break
            time.sleep(.2)
        assert (r/'oneos_return').read_bytes()==b'app\n'
        print('PASS GTK action posted app request',flush=True)
while not (r/'stop').exists():time.sleep(.5)
