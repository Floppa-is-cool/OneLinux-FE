"""One private read-only AccountsService account for the Pantheon shell."""
import os,pwd,dbus,dbus.service
from dbus.mainloop.glib import DBusGMainLoop
from gi.repository import GLib
from pathlib import Path
DBusGMainLoop(set_as_default=True)
bus=dbus.SystemBus()
A='org.freedesktop.Accounts'
U=A+'.User'
base='/org/freedesktop/Accounts'
uid=os.getuid()
user=pwd.getpwuid(uid)
assert uid and user.pw_name=='pantheon'
path=base+'/User'+str(uid)
name=dbus.service.BusName(A,bus,do_not_queue=True)
P='org.freedesktop.DBus.Properties'
class Object(dbus.service.Object):
    @dbus.service.method(P,in_signature='s',out_signature='a{sv}')
    def GetAll(self,iface):
        return self.props if iface==self.iface else {}
    @dbus.service.method(P,in_signature='ss',out_signature='v')
    def Get(self,iface,key):
        return self.GetAll(iface)[key]
class User(Object):
    iface=U
    props=dict(Uid=dbus.UInt64(uid),UserName='pantheon',RealName='OneLinux FE',HomeDirectory=user.pw_dir,
               SystemAccount=False,LocalAccount=True,Locked=False,AccountType=0,Language='en_US.UTF-8',
               IconFile='',Session='pantheon',XSession='pantheon',SessionType='x11',Shell='/bin/bash',
               PasswordMode=0,AutomaticLogin=False,LoginFrequency=dbus.UInt64(1),LoginTime=dbus.Int64(0))
class Manager(Object):
    iface=A
    props=dict(HasMultipleUsers=False,HasNoUsers=False,DaemonVersion='OneLinux-FE')
    @dbus.service.method(A,out_signature='ao')
    def ListCachedUsers(self):return [path]
    @dbus.service.method(A,in_signature='x',out_signature='o')
    def FindUserById(self,value):
        if value!=uid:raise dbus.exceptions.DBusException('Unknown user')
        return path
    @dbus.service.method(A,in_signature='s',out_signature='o')
    def FindUserByName(self,value):
        if value!='pantheon':raise dbus.exceptions.DBusException('Unknown user')
        return path
m=Manager(bus,base)
u=User(bus,path)
Path('/run/user/12000/accounts-ready').touch()
GLib.MainLoop().run()
