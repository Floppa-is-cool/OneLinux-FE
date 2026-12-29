#!/usr/bin/python3
"""Small GTK clients for the ARM64 base. Do not start a package manager."""
import sys,gi
gi.require_version('Gtk','3.0')
from gi.repository import Gtk
mode=sys.argv[1]
window=Gtk.Window(title=mode)
window.set_default_size(1024,680)
box=Gtk.Box(orientation=Gtk.Orientation.VERTICAL)
window.add(box)
window.connect('destroy',Gtk.main_quit)
bar=Gtk.Box(spacing=8,margin=8)
box.pack_start(bar,False,False,0)
def button(label,cb):
    b=Gtk.Button(label=label)
    b.connect('clicked',lambda *_:cb())
    bar.add(b)
if mode=='Web':
    gi.require_version('WebKit2','4.1')
    from gi.repository import WebKit2
    web=WebKit2.WebView()
    entry=Gtk.Entry()
    entry.set_placeholder_text('Enter an HTTPS address')
    def go(*_):
        addr=entry.get_text().strip()
        if addr and '://' not in addr:addr='https://'+addr
        if addr.startswith(('https://','http://')):web.load_uri(addr)
    button('Back',web.go_back)
    button('Forward',web.go_forward)
    bar.pack_start(entry,True,True,0)
    entry.connect('activate',go)
    web.connect('notify::uri',lambda v,_:entry.set_text(v.get_uri() or ''))
    button('Go',go)
    box.pack_start(web,True,True,0)
elif mode in ('Music','Videos'):
    gi.require_version('Gst','1.0')
    from gi.repository import Gst
    Gst.init(None)
    player=Gst.ElementFactory.make('playbin')
    if mode=='Videos':
        sink=Gst.ElementFactory.make('gtksink')
        player.set_property('video-sink',sink)
        box.pack_start(sink.get_property('widget'),True,True,0)
    else:window.set_default_size(580,160)
    status=Gtk.Label(label='Open a local file')
    box.add(status)
    def open_media():
        dialog=Gtk.FileChooserDialog(title='Open media',transient_for=window,action=Gtk.FileChooserAction.OPEN)
        dialog.add_buttons('Cancel',Gtk.ResponseType.CANCEL,'Open',Gtk.ResponseType.OK)
        if dialog.run()==Gtk.ResponseType.OK:
            player.set_state(Gst.State.NULL)
            player.set_property('uri',dialog.get_uri())
            status.set_text(dialog.get_filename().split('/')[-1])
            player.set_state(Gst.State.PLAYING)
        dialog.destroy()
    bus=player.get_bus()
    bus.add_signal_watch()
    bus.connect('message::error',lambda b,m:status.set_text(m.parse_error()[0].message))
    button('Open',open_media)
    for name in ['Playing','Paused','Ready']:
        button(dict(Playing='Play',Paused='Pause',Ready='Stop')[name],
               lambda n=name:player.set_state(getattr(Gst.State,n.upper())))
elif mode=='Maps':
    gi.require_version('GtkChamplain','0.12')
    gi.require_version('GtkClutter','1.0')
    from gi.repository import GtkClutter,GtkChamplain
    GtkClutter.init([])
    embed=GtkChamplain.Embed()
    view=embed.get_view()
    view.set_zoom_level(3)
    view.center_on(30,0)
    button('Zoom in',view.zoom_in)
    button('Zoom out',view.zoom_out)
    bar.add(Gtk.Label(label='© OpenStreetMap contributors'))
    box.pack_start(embed,True,True,0)
else:raise SystemExit(2)
window.show_all()
Gtk.main()
if mode in ('Music','Videos'):player.set_state(Gst.State.NULL)
