"""Private GTK test. The radio broker is replaced, and no devices are accessed."""
import time,os
from unittest.mock import patch
import wireless as w

calls=[]
def mock_request(action,**fields):
    calls.append(action)
    if action=='results':return {'names':['Test network']}
    return dict(available=['wifi','hci'],blue=False,owned=action=='join',wifi='Test idle')

def drain(ms=200):
    until=time.monotonic()+ms/1000
    while time.monotonic()<until:
        while w.Gtk.events_pending():w.Gtk.main_iteration_do(False)
        time.sleep(.005)

with patch.object(w,'request',mock_request):
    window=w.Wireless()
    drain()
    assert window.scan.get_sensitive() and window.discover.get_sensitive()
    window.command('results')
    drain()
    assert window.network.get_child().get_text()=='Test network'
    window.password.set_text('test-only')
    assert not window.password.get_visibility()
    window.join.clicked()
    drain()
    assert 'join' in calls and not window.password.get_text()
    window.leave.clicked()
    drain()
    assert 'wifi-off' in calls
    print('PASS GTK wireless window, test network selection, hidden password and disconnect')
    window.result('status',dict(available=['unavailable','absent'],blue=False,owned=False,wifi=''))
    assert not window.scan.get_sensitive() and not window.discover.get_sensitive()
    print('PASS missing interface state')
    # Verify the real GIO registration path on a disposable D-Bus.
    window.result('status',dict(available=['wifi','hci'],blue=True,owned=False,wifi=''))
    real=w.Gio.DBusConnection.new_for_address_sync
    def connect(address,flags,observer,cancellable):
        return real(os.environ['DBUS_SESSION_BUS_ADDRESS'],flags,observer,cancellable)
    with patch.object(w.Gio.DBusConnection,'new_for_address_sync',connect),patch.object(window,'call') as method:
        window.open_bus()
        assert method.call_args.args[2]=='RegisterAgent'
        window.reload(True)
        reply=method.call_args.kwargs['done']
        reply(({'/org/bluez/hci0':{w.ADAPTER:{}},'/org/bluez/hci0/dev_TEST':{w.DEVICE:{'Alias':'Mock device'}}},))
        assert window.devices.get_active_id()=='/org/bluez/hci0/dev_TEST'
        assert method.call_args.args[2]=='Set'
        window.pair.clicked()
        assert method.call_args.args[2]=='Pair'
        method.call_args.kwargs['done'](())
        window.link.clicked()
        assert method.call_args.args[2]=='Connect'
    print('PASS GIO pairing agent registration, mock adapter, Pair and Connect actions')
