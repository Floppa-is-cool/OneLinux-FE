"""Minimal private GNOME session registration for the guest shell."""
import dbus,dbus.service
from dbus.mainloop.glib import DBusGMainLoop
from gi.repository import GLib
from pathlib import Path
DBusGMainLoop(set_as_default=True)
bus=dbus.SessionBus()
S='org.gnome.SessionManager'
base='/org/gnome/SessionManager'
name=dbus.service.BusName(S,bus,do_not_queue=True)
clients={}
class Client(dbus.service.Object):
    @dbus.service.method(S+'.ClientPrivate',in_signature='bs')
    def EndSessionResponse(self,ok,reason):pass
class Manager(dbus.service.Object):
    @dbus.service.method(S,in_signature='ss',out_signature='o')
    def RegisterClient(self,app,startup):
        path=base+'/Client'+str(GLib.get_monotonic_time())
        clients[path]=Client(bus,path)
        return path
    @dbus.service.method(S,in_signature='o')
    def UnregisterClient(self,path):
        if path in clients:clients.pop(path).remove_from_connection()
    @dbus.service.method(S,out_signature='b')
    def IsSessionRunning(self):return True
    @dbus.service.method(S,out_signature='ao')
    def GetClients(self):return list(clients)
m=Manager(bus,base)
Path('/run/user/12000/registration-ready').touch()
GLib.MainLoop().run()
