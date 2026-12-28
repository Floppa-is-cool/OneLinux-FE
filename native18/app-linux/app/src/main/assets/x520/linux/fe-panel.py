"""User-level controls. A return request ends only this desktop."""
import gi,subprocess
from pathlib import Path
gi.require_version('Gtk','3.0')
from gi.repository import Gtk,Gdk,GLib,GdkPixbuf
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
label('Pantheon   ·   ARM64   ·   '+('Xclipse 540 via VirGL' if os.getenv('GALLIUM_DRIVER')=='virpipe' else 'llvmpipe software rendering'))
if (run/'home-error').exists():
    label('Home write failed. Settings and cache are temporary.')
power=Gtk.Label(xalign=0)
box.add(power)
def refresh_power():
    try:
        power.set_text(Path('/run/one-elementary/battery').read_text().strip())
    except OSError:
        power.set_text('Battery status unavailable')
    return True
refresh_power()
GLib.timeout_add_seconds(10,refresh_power)
row=Gtk.Box(spacing=10,homogeneous=True)
box.add(row)
def open_app(button,name):
    subprocess.Popen(name)
for name,cmd in [('Home',['io.elementary.files','/home/pantheon']),('Terminal',['io.elementary.terminal']),('Settings',['io.elementary.settings'])]:
    b=Gtk.Button(label=name)
    b.connect('clicked',open_app,cmd)
    row.add(b)
tools=Gtk.Box(spacing=10,homogeneous=True)
box.add(tools)
for title,command in [('Code','io.elementary.code'),('Calculator','gnome-calculator'),('Monitor','io.elementary.monitor')]:
    button=Gtk.Button(label=title)
    button.connect('clicked',open_app,[command])
    tools.add(button)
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
label('<small>Private session  ·  OneOS Linux · Hold both volume keys for 3 seconds to return.</small>')
def leave(*_):
    subprocess.Popen(['/usr/bin/python3','-I','-B','/run/one-elementary/switch-oneui.py'])
b=Gtk.Button(label='Switch to One UI…')
b.connect('clicked',leave)
box.add(b)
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
