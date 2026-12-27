"""User-level controls. A return request ends only this desktop."""
import gi,subprocess
from pathlib import Path
gi.require_version('Gtk','3.0')
from gi.repository import Gtk,Gdk,GLib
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
row=Gtk.Box(spacing=10,homogeneous=True)
box.add(row)
def open_app(button,name):
    subprocess.Popen([name])
for name,cmd in [('Files','io.elementary.files'),('Terminal','io.elementary.terminal'),('Settings','io.elementary.settings')]:
    b=Gtk.Button(label=name)
    b.connect('clicked',open_app,cmd)
    row.add(b)
box.add(Gtk.Separator())
label('<small>Private session  ·  OneOS Linux · Hold both volume keys for 3 seconds to return.</small>')
def leave(*_):
    d=Gtk.MessageDialog(transient_for=window,modal=True,message_type=Gtk.MessageType.QUESTION,
            buttons=Gtk.ButtonsType.NONE,text='End the Linux desktop?')
    d.format_secondary_text('Save open documents first. Only Linux applications will close.')
    d.add_button('Cancel',Gtk.ResponseType.CANCEL)
    d.add_button('End session',Gtk.ResponseType.OK)
    d.set_default_response(Gtk.ResponseType.CANCEL)
    response=d.run()
    d.destroy()
    if response==Gtk.ResponseType.OK:
        (run/'stop').touch()
        window.destroy()
b=Gtk.Button(label='Return to One UI…')
b.connect('clicked',leave)
box.add(b)
window.show_all()
def visible():
    (run/'panel-visible').touch()
    return False
GLib.timeout_add(2000,visible)
Gtk.main()
