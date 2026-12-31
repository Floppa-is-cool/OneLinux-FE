"""User-level controls. A return request ends only this desktop."""
import gi,subprocess,json,time,os
from pathlib import Path
gi.require_version('Gtk','3.0')
from gi.repository import Gtk,Gdk,GLib,GdkPixbuf,Gio
run=Path('/run/user/12000')
window=Gtk.Window(title='Pantheon session')
window.set_position(Gtk.WindowPosition.CENTER)
window.set_default_size(535,310)
window.set_resizable(False)
window.connect('destroy',Gtk.main_quit)
box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=15,margin=28)
window.add(box)
def label(markup):
    w=Gtk.Label()
    w.set_markup(markup)
    w.set_xalign(0)
    box.add(w)
label('<span weight="bold" size="xx-large">Galaxy Tab S10 FE</span>')
import os
label('Pantheon   ·   ARM64   ·   '+('Xclipse 540 via RADV + Zink' if os.getenv('GALLIUM_DRIVER')=='zink' else 'Xclipse 540 via RadeonSI • X11 copy' if os.getenv('GALLIUM_DRIVER')=='radeonsi' else 'Xclipse 540 via VirGL' if os.getenv('GALLIUM_DRIVER')=='virpipe' else 'llvmpipe software rendering'))
if (run/'home-alternate').exists():
    label('Using alternate persistent home in /run/fe-home')
if (run/'home-error').exists():
    label('Temporary home. Files and settings disappear on exit.')
power=Gtk.Label(xalign=0)
box.add(power)
def refresh_power():
    try:
        path=Path('/run/one-elementary/battery.json')
        if not -5 <= time.time()-path.stat().st_mtime <= 100: raise ValueError()
        data=json.loads(path.read_text())
        pct=data['percentage']
        level=f"{pct}% · {data['status'].replace('_',' ').lower()}" if type(pct)==int and 0<=pct<=100 else 'unknown'
        power.set_text(f"Battery {level}   ·   Wi-Fi link {data['wlan']}   ·   Bluetooth radio {data['bluetooth']}")
    except (OSError,ValueError,TypeError,KeyError):
        power.set_text('Battery status unavailable')
    return True
refresh_power()
GLib.timeout_add_seconds(10,refresh_power)
handoff=os.getenv('FE_NET','none')
if handoff not in ('wifi','offline'):
    label({'private':'Private DNS active · no resolver shared','vpn':'VPN active · no resolver shared'}.get(handoff,'No validated Wi-Fi resolver available'))
wireless=Gtk.Button(label='Wi-Fi & Bluetooth')
wireless.connect('clicked',lambda *_:subprocess.Popen(['/usr/bin/python3','-I','-B','/tmp/fe-radio/wireless.py']))
box.add(wireless)
def saving(button):
    flag=run/'save-power'
    if button.get_active():flag.touch(exist_ok=True)
    else:flag.unlink(missing_ok=True)
toggle=Gtk.CheckButton(label='Save power · limit desktop copies to 30 FPS')
toggle.connect('toggled',saving)
box.add(toggle)
def applications(*_):
    chooser=Gtk.Window(title='Applications',transient_for=window)
    chooser.set_default_size(520,510)
    content=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=8,margin=14)
    chooser.add(content)
    search=Gtk.SearchEntry()
    content.add(search)
    scroll=Gtk.ScrolledWindow()
    content.pack_start(scroll,True,True,0)
    items=Gtk.ListBox()
    scroll.add(items)
    def launch(_,row):
        try:
            if row.app.launch([],None):chooser.destroy()
        except GLib.Error as err:search.set_placeholder_text(err.message)
    for app in sorted(Gio.AppInfo.get_all(),key=lambda a:a.get_display_name().casefold()):
        if not app.should_show() or app.get_executable().split('/')[-1] in ('io.elementary.dock','io.elementary.wingpanel','gala'):continue
        row=Gtk.ListBoxRow()
        row.app=app
        row.add(Gtk.Label(label=app.get_display_name(),xalign=0,margin=10))
        items.add(row)
    items.set_filter_func(lambda row:search.get_text().casefold() in row.app.get_display_name().casefold())
    search.connect('search-changed',lambda _:items.invalidate_filter())
    items.connect('row-activated',launch)
    chooser.show_all()
    search.grab_focus()
all_apps=Gtk.Button(label='Applications')
all_apps.connect('clicked',applications)
box.add(all_apps)
row=Gtk.Box(spacing=10,homogeneous=True)
box.add(row)
def open_app(button,name):
    subprocess.Popen(name)
for name,cmd in [('Home',['io.elementary.files',str(Path.home())]),('Terminal',['io.elementary.terminal']),('Settings',['io.elementary.settings'])]:
    b=Gtk.Button(label=name)
    b.connect('clicked',open_app,cmd)
    row.add(b)
tools=Gtk.Box(spacing=10,homogeneous=True)
box.add(tools)
for title,command in [('Code','io.elementary.code'),('Calculator','gnome-calculator'),('Monitor','io.elementary.monitor')]:
    button=Gtk.Button(label=title)
    button.connect('clicked',open_app,[command])
    tools.add(button)
# XTest sends evdev keycodes to the focused X11 client. Never capture text.
def keyboard(button):
    import ctypes as c
    if getattr(button,'keys',None):
        button.keys.destroy()
        return
    x=c.CDLL('libX11.so.6')
    xt=c.CDLL('libXtst.so.6')
    x.XOpenDisplay.restype=c.c_void_p
    d=c.c_void_p(x.XOpenDisplay(None))
    if not d:return
    keys=button.keys=Gtk.Window(title='Keyboard')
    keys.set_accept_focus(False)
    keys.set_focus_on_map(False)
    keys.set_keep_above(True)
    keys.set_resizable(False)
    def close(*_):
        button.keys=None
        x.XCloseDisplay(d)
    keys.connect('destroy',close)
    rows=Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=4,margin=8)
    keys.add(rows)
    shift=Gtk.ToggleButton(label='Shift')
    def send(_,code):
        if shift.get_active():xt.XTestFakeKeyEvent(d,50,1,0)
        xt.XTestFakeKeyEvent(d,code+8,1,0)
        xt.XTestFakeKeyEvent(d,code+8,0,0)
        if shift.get_active():
            xt.XTestFakeKeyEvent(d,50,0,0)
            shift.set_active(False)
        x.XFlush(d)
    for chars,first,extra in [('1234567890-=',2,[('⌫',14)]),('qwertyuiop[]',16,[('Tab',15)]),
                              ("asdfghjkl;'",30,[('Enter',28)]),('zxcvbnm,./',44,[('Shift',42)]),
                              ('',0,[('Esc',1),('Space',57),('←',105),('↑',103),('↓',108),('→',106)])]:
        line=Gtk.Box(spacing=4)
        rows.add(line)
        for text,code in [(ch,i) for i,ch in enumerate(chars,first)]+extra:
            key=shift if code==42 else Gtk.Button(label=text)
            key.set_can_focus(False)
            key.set_size_request(64,58)
            if code!=42:key.connect('clicked',send,code)
            line.pack_start(key,True,True,0)
    keys.show_all()
    w,h=keys.get_size()
    keys.move(max(0,(2304-w)//2),max(0,1440-h-100))
kb=Gtk.Button(label='Keyboard')
kb.connect('clicked',keyboard)
tools.add(kb)
clients=Gtk.Box(spacing=10,homogeneous=True)
box.add(clients)
for title in ['Web','Maps','Music','Videos']:
    button=Gtk.Button(label=title)
    button.connect('clicked',open_app,['/usr/bin/python3','/opt/fe/apps.py',title])
    clients.add(button)
# Use the two halves of this narrow divider as a known composite signature.
strip=Gtk.Box(homogeneous=True)
box.add(strip)
colors=('#3877db','#20b6aa')
markers=[]
for color in colors:
    item=Gtk.EventBox()
    image=GdkPixbuf.Pixbuf.new(GdkPixbuf.Colorspace.RGB,False,8,180,6)
    image.fill(int(color[1:]+'ff',16))
    item.add(Gtk.Image.new_from_pixbuf(image))
    strip.pack_start(item,True,True,0)
    markers.append(item)
label('<small>Private session  ·  OneLinux-FE · Hold both volume keys for 3 seconds to return.</small>')
def leave(*_):
    subprocess.Popen(['/usr/bin/python3','-I','-B','/run/one-elementary/switch-oneui.py'])
b=Gtk.Button(label='Switch to One UI…')
b.connect('clicked',leave)
box.add(b)
# The session window remains reachable from the backup bar.
if (run/'backup-bar').exists():
    window.connect('delete-event',lambda *_: window.hide() or True)
    bar=Gtk.Window(title='OneLinux-FE Applications')
    bar.set_type_hint(Gdk.WindowTypeHint.DOCK)
    bar.set_decorated(False)
    bar.set_keep_above(True)
    bar.set_skip_taskbar_hint(True)
    bar.stick()
    bar.set_default_size(Gdk.Screen.get_default().get_width(),36)
    bar.move(0,0)
    actions=Gtk.Box(spacing=8)
    bar.add(actions)
    for title,fn in [('Applications',applications),('Files',lambda *_:open_app(None,['io.elementary.files'])),
                     ('Terminal',lambda *_:open_app(None,['io.elementary.terminal'])),
                     ('Session',lambda *_:window.present())]:
        btn=Gtk.Button(label=title)
        btn.connect('clicked',fn)
        actions.add(btn)
    exit_button=Gtk.Button(label='Switch to One UI')
    exit_button.connect('clicked',leave)
    actions.pack_end(exit_button,False,False,0)
    bar.show_all()
    def prefer_native():
        if (run/'backup-bar').exists():return True
        bar.hide()
        return False
    GLib.timeout_add_seconds(2,prefer_native)
window.show_all()
def visible():
    import os
    with open('/tmp/fb/fb.bin','rb',buffering=0) as fb:
        for item,color in zip(markers,colors):
            _,x,y=item.get_window().get_origin()
            x+=item.get_allocated_width()//2
            y+=item.get_allocated_height()//2
            if not (40<=x<2264 and 0<=y<1440):return True
            for dx in (-32,0,32):
                pixel=os.pread(fb.fileno(),3,4096+4*(2304*y+x+dx))
                if len(pixel)!=3 or any(abs(a-b)>8 for a,b in zip(pixel,bytes.fromhex(color[1:])[::-1])):return True
    (run/'panel-visible').touch()
    return False
GLib.timeout_add(400,visible)
Gtk.main()
