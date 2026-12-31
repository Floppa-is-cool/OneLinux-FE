"""Non-root Pantheon control window. No system or session settings are saved."""
import json, os, socket, threading
from pathlib import Path
import gi
gi.require_version('Gtk','3.0')
from gi.repository import Gtk,GLib,Gio

ROOT='/run/fe-radio/'
ADAPTER='org.bluez.Adapter1'
DEVICE='org.bluez.Device1'
AGENT='/io/oneelementary/Agent'
AGENT_XML='''<node><interface name="org.bluez.Agent1">
<method name="Release"/><method name="Cancel"/>
<method name="DisplayPasskey"><arg type="o"/><arg type="u"/><arg type="q"/></method>
<method name="DisplayPinCode"><arg type="o"/><arg type="s"/></method>
<method name="RequestConfirmation"><arg type="o"/><arg type="u"/></method>
<method name="RequestAuthorization"><arg type="o"/></method>
<method name="AuthorizeService"><arg type="o"/><arg type="s"/></method>
</interface></node>'''

def request(action,**fields):
    with socket.socket(socket.AF_UNIX,socket.SOCK_SEQPACKET) as s:
        s.settimeout(15)
        s.connect(ROOT+'control')
        s.sendall(json.dumps(dict(fields,action=action)).encode())
        return json.loads(s.recv(32768))

def label(parent,text):
    item=Gtk.Label(label=text,xalign=0,wrap=True,max_width_chars=58)
    parent.pack_start(item,False,False,0)
    return item

def row(parent):
    box=Gtk.Box(spacing=8,homogeneous=True)
    parent.pack_start(box,False,False,0)
    return box

def button(parent,title,call):
    item=Gtk.Button(label=title)
    item.connect('clicked',lambda *_:call())
    parent.add(item)
    return item

class Wireless:
    def __init__(self):
        self.window=Gtk.Window(title='Wi-Fi & Bluetooth')
        self.window.set_default_size(565,410)
        self.window.connect('destroy',self.close)
        book=Gtk.Notebook()
        self.window.add(book)
        wifi,blue=[Gtk.Box(orientation=Gtk.Orientation.VERTICAL,spacing=12,margin=22) for _ in range(2)]
        book.append_page(wifi,Gtk.Label(label='Wi-Fi'))
        book.append_page(blue,Gtk.Label(label='Bluetooth'))
        self.wifi=label(wifi,'Checking wlan0…')
        self.network=Gtk.ComboBoxText.new_with_entry()
        self.network.get_child().set_placeholder_text('Network name')
        wifi.add(self.network)
        self.password=Gtk.Entry(visibility=False,placeholder_text='WPA2 Personal password')
        self.password.set_input_purpose(Gtk.InputPurpose.PASSWORD)
        wifi.add(self.password)
        buttons=row(wifi)
        self.scan=button(buttons,'Scan',lambda:self.command('scan'))
        self.join=button(buttons,'Connect',self.connect)
        self.leave=button(buttons,'Disconnect',lambda:self.command('wifi-off'))
        label(wifi,'Only WPA2 Personal networks are listed. For a hidden network, enter its name. The password stays in memory for this session. Disconnect affects only a Linux connection.')
        button(wifi,'Check internet access via elementary.io',self.check)
        self.online=label(wifi,'')
        self.bluetooth=label(blue,'Checking controller…')
        self.devices=Gtk.ComboBoxText()
        blue.add(self.devices)
        buttons=row(blue)
        self.discover=button(buttons,'Scan',self.search)
        self.pair=button(buttons,'Pair',lambda:self.device_action('Pair'))
        self.link=button(buttons,'Connect',lambda:self.device_action('Connect'))
        self.unlink=button(buttons,'Disconnect',lambda:self.device_action('Disconnect'))
        self.off=button(blue,'Stop Linux Bluetooth',self.poweroff)
        label(blue,'Pair only your own accessories. Pairing is temporary and can replace a pairing on the accessory. Linux Bluetooth audio profiles are unavailable.')
        self.bus=self.adapter=self.pending=None
        self.busy=False
        self.window.show_all()
        self.refresh()
        GLib.timeout_add_seconds(4,self.refresh)

    def close(self,*_):
        if self.bus and self.adapter:
            self.call(self.adapter,ADAPTER,'StopDiscovery',ignore=True)
        Gtk.main_quit()

    def check(self):
        def probe():
            try:
                with socket.create_connection(('elementary.io',443),timeout=4):result='DNS and TCP connection succeeded'
            except OSError:result='Could not reach elementary.io'
            GLib.idle_add(self.online.set_text,result)
        self.online.set_text('Checking…')
        threading.Thread(target=probe,daemon=True).start()

    def command(self,action,**fields):
        if self.busy:return
        self.busy=True
        def background():
            try:reply=request(action,**fields)
            except Exception:reply={'error':'Radio service unavailable'}
            GLib.idle_add(self.result,action,reply)
        threading.Thread(target=background,daemon=True).start()

    def result(self,action,reply):
        self.busy=False
        if 'error' in reply:
            target=self.bluetooth if action.startswith('bt') else self.wifi
            target.set_text(reply['error'])
            if action=='status':self.bluetooth.set_text(reply['error'])
            return
        if action=='scan':
            self.wifi.set_text('Looking for networks…')
            GLib.timeout_add(2700,lambda:self.command('results'))
        elif action=='results':
            self.network.remove_all()
            for name in reply['names']:self.network.append_text(name)
            if reply['names']:self.network.set_active(0)
            self.wifi.set_text('Select a network or type its name' if reply['names'] else 'No compatible networks found')
        else:
            available=reply['available']
            allowed='wifi' in available or reply['owned']
            self.scan.set_sensitive(allowed)
            self.join.set_sensitive(allowed)
            self.leave.set_sensitive(reply['owned'])
            if allowed:self.wifi.set_text(reply['wifi'])
            elif 'shared' in available:self.wifi.set_text('Using the existing One UI link. Check internet access below.')
            else:
                reason=os.getenv('FE_NET','none')
                self.wifi.set_text({'private':'Private DNS active in One UI','vpn':'VPN active in One UI'}.get(reason,
                    'No idle wlan0. Enable Wi-Fi in One UI before switching.'))
            bt='hci' in available or 'h4' in available or reply['blue']
            self.discover.set_sensitive(bt)
            self.off.set_sensitive(reply['blue'])
            for item in (self.pair,self.link,self.unlink):item.set_sensitive(reply['blue'])
            if not reply['blue'] and self.bus:
                self.bus=self.adapter=self.pending=None
                self.devices.remove_all()
            if not bt:self.bluetooth.set_text('No supported idle controller. Check Bluetooth in One UI.')
            elif not reply['blue']:self.bluetooth.set_text('Scan to start Linux Bluetooth')
            if action=='bt-on':self.open_bus()
            if action=='bt-off':
                self.bus=self.adapter=None
                self.devices.remove_all()
            if self.bus and not self.pending:self.reload()

    def refresh(self):
        self.command('status')
        return True

    def connect(self):
        if self.busy:return
        self.command('join',ssid=self.network.get_child().get_text(),password=self.password.get_text())
        self.password.set_text('')

    def call(self,path,interface,method,args=None,done=None,ignore=False):
        if not self.bus:return
        def finish(bus,result):
            try:value=bus.call_finish(result).unpack()
            except GLib.Error as err:
                if not ignore:
                    self.pending=None
                    self.bluetooth.set_text('Bluetooth · '+method+' failed')
                return
            if done:done(value)
        self.bus.call('org.bluez',path,interface,method,args,None,Gio.DBusCallFlags.NONE,
                      90000 if method=='Pair' else 15000,None,finish)

    def open_bus(self):
        try:
            flags=Gio.DBusConnectionFlags.AUTHENTICATION_CLIENT|Gio.DBusConnectionFlags.MESSAGE_BUS_CONNECTION
            self.bus=Gio.DBusConnection.new_for_address_sync('unix:path='+ROOT+'bluebus',flags,None,None)
            info=Gio.DBusNodeInfo.new_for_xml(AGENT_XML).interfaces[0]
            self.bus.register_object(AGENT,info,self.agent,None,None)
            self.call('/org/bluez','org.bluez.AgentManager1','RegisterAgent',
                      GLib.Variant('(os)',(AGENT,'DisplayYesNo')),lambda _:self.reload(True))
        except GLib.Error:self.bluetooth.set_text('Cannot reach BlueZ')

    def agent(self,bus,sender,path,iface,method,params,invocation):
        args=params.unpack()
        if method in ('Cancel','Release'):
            self.pending=None
        elif not args or args[0]!=self.pending:
            return invocation.return_dbus_error('org.bluez.Error.Rejected','No active pairing')
        elif method in ('DisplayPasskey','DisplayPinCode'):
            pin=str(args[1]).zfill(6) if method=='DisplayPasskey' else args[1]
            self.bluetooth.set_text('Type '+pin+' on the accessory and press Enter')
        else:
            text='Allow pairing with the selected device?'
            if method=='RequestConfirmation':text='Does the accessory show %06d?'%args[1]
            dialog=Gtk.MessageDialog(transient_for=self.window,modal=True,buttons=Gtk.ButtonsType.YES_NO,text=text)
            dialog.set_default_response(Gtk.ResponseType.NO)
            answer=dialog.run()
            dialog.destroy()
            if answer!=Gtk.ResponseType.YES or args[0]!=self.pending:
                return invocation.return_dbus_error('org.bluez.Error.Rejected','Declined')
        invocation.return_value(None)

    def reload(self,start=False):
        def update(reply):
            objects=reply[0]
            adapters=[p for p,obj in objects.items() if ADAPTER in obj]
            if len(adapters)!=1:
                self.bluetooth.set_text('BlueZ needs one available controller')
                return
            self.adapter=adapters[0]
            current=self.devices.get_active_id()
            self.devices.remove_all()
            for path,ifaces in objects.items():
                if DEVICE not in ifaces:continue
                dev=ifaces[DEVICE]
                name=str(dev.get('Alias',dev.get('Address','Device')))[:46]
                suffix=' · Connected' if dev.get('Connected') else ' · Paired' if dev.get('Paired') else ''
                self.devices.append(path,name+suffix)
            if not current or not self.devices.set_active_id(current):self.devices.set_active(0)
            if start:
                self.call(self.adapter,'org.freedesktop.DBus.Properties','Set',
                    GLib.Variant('(ssv)',(ADAPTER,'Powered',GLib.Variant('b',True))),lambda _:self.search())
        self.call('/','org.freedesktop.DBus.ObjectManager','GetManagedObjects',done=update)

    def search(self):
        if not self.bus or not self.adapter:
            self.bluetooth.set_text('Starting Bluetooth…')
            self.command('bt-on')
            return
        self.bluetooth.set_text('Scanning for 15 seconds…')
        self.call(self.adapter,ADAPTER,'StartDiscovery')
        def end():
            if self.bus and self.adapter:
                self.call(self.adapter,ADAPTER,'StopDiscovery',ignore=True)
                if not self.pending:self.bluetooth.set_text('Select a device')
        GLib.timeout_add_seconds(15,end)

    def device_action(self,method):
        path=self.devices.get_active_id()
        if not path or self.pending:return
        self.pending=path
        self.bluetooth.set_text(method+'…')
        def done(_):
            self.pending=None
            self.bluetooth.set_text({'Pair':'Paired · choose Connect','Connect':'Connected','Disconnect':'Disconnected'}[method])
            self.reload()
        self.call(path,DEVICE,method,done=done)

    def poweroff(self):
        if self.bus and self.adapter:
            self.call(self.adapter,'org.freedesktop.DBus.Properties','Set',
                      GLib.Variant('(ssv)',(ADAPTER,'Powered',GLib.Variant('b',False))),ignore=True)
        self.command('bt-off')

if __name__=='__main__':
    Wireless()
    Gtk.main()
