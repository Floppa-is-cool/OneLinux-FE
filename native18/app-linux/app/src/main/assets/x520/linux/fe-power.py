"""Read-only subset of UPower for a single Android battery."""
import dbus, dbus.service, json, time
from dbus.mainloop.glib import DBusGMainLoop
from gi.repository import GLib
from pathlib import Path
DBusGMainLoop(set_as_default=True)
U='org.freedesktop.UPower'
D=U+'.Device'
P='org.freedesktop.DBus.Properties'
ROOT='/org/freedesktop/UPower'
DISPLAY=ROOT+'/devices/DisplayDevice'
BAT=ROOT+'/devices/battery_android'
class Props(dbus.service.Object):
    def __init__(self,bus,path,key):
        super().__init__(bus,path)
        self.key=key
        self.values={}
    @dbus.service.method(P,in_signature='s',out_signature='a{sv}')
    def GetAll(self,key):
        return self.values if key==self.key else {}
    @dbus.service.method(P,in_signature='ss',out_signature='v')
    def Get(self,key,item):
        return self.GetAll(key)[item]
    @dbus.service.signal(P,signature='sa{sv}as')
    def PropertiesChanged(self,key,data,invalid): pass
    def update(self,**values):
        if self.values!=values:
            self.values=values
            self.PropertiesChanged(self.key,values,[])
class Manager(Props):
    @dbus.service.method(U,in_signature='',out_signature='ao')
    def EnumerateDevices(self): return [BAT] if self.present else []
    @dbus.service.signal(U,signature='o')
    def DeviceAdded(self,path): pass
    @dbus.service.signal(U,signature='o')
    def DeviceRemoved(self,path): pass
    @dbus.service.method(U,in_signature='',out_signature='o')
    def GetDisplayDevice(self): return DISPLAY
    @dbus.service.method(U,in_signature='',out_signature='s')
    def GetCriticalAction(self): return 'Ignore'
bus=dbus.SystemBus()
manager=Manager(bus,ROOT,U)
manager.present=False
devices=[Props(bus,p,D) for p in (BAT,DISPLAY)]
def refresh():
    try:
        f=Path('/run/one-elementary/battery.json')
        data=json.loads(f.read_text())
        percent=float(data['percentage'])
        if not 0<=percent<=100 or not -5<=time.time()-f.stat().st_mtime<=100: raise ValueError()
        state={'CHARGING':1,'DISCHARGING':2,'FULL':4,'NOT_CHARGING':5}.get(data['status'],0)
    except (OSError,ValueError,TypeError,KeyError):
        percent,state=0.,0
    manager.update(DaemonVersion='1.90.3',OnBattery=dbus.Boolean(state==2),LidIsPresent=False)
    for d in devices:
        d.update(Type=dbus.UInt32(2),State=dbus.UInt32(state),PowerSupply=True,
                 BatteryLevel=dbus.UInt32(1 if state else 0),
                 UpdateTime=dbus.UInt64(int(f.stat().st_mtime) if state else 0),
                 Technology=dbus.UInt32(0),HasHistory=False,HasStatistics=False,
                 Serial='',Vendor='Samsung',
                 Percentage=dbus.Double(percent),IsPresent=dbus.Boolean(state!=0),
                 IsRechargeable=True,Model='Android',NativePath='android',
                 IconName='battery-missing-symbolic' if not state else 'battery-level-%d-symbolic'%(int(percent/10)*10))
    if manager.present!=bool(state):
        manager.present=bool(state)
        (manager.DeviceAdded if state else manager.DeviceRemoved)(BAT)
    return True
refresh()
owner=dbus.service.BusName(U,bus,do_not_queue=True)
GLib.timeout_add_seconds(10,refresh)
GLib.MainLoop().run()
