"""Simulate Linux join, lease and cleanup. No privilege, interfaces or network needed."""
import json, os, runpy, sys, tempfile, unittest
from pathlib import Path
from unittest.mock import patch, Mock
import server as s

lease=dict(ip='192.168.3.15',subnet='255.255.255.0',router='192.168.3.1',
           dns='192.168.3.1 192.168.3.2',lease='3600')

class TestRadio(unittest.TestCase):
    def setUp(self):
        work=tempfile.TemporaryDirectory()
        self.addCleanup(work.cleanup)
        base=Path(work.name)
        for key in ('HOST','DNS','LEASE'):
            change=patch.object(s,key,base/key)
            change.start()
            self.addCleanup(change.stop)
        s.HOST.write_text('wifi hci')
        s.DNS.write_bytes(b'original')
        self.wifi=s.Wifi()
        self.bt=s.Bluetooth()
        self.calls=[]
        change=patch.object(s,'ip',side_effect=self.ip)
        change.start()
        self.addCleanup(change.stop)

    def ip(self,*args,**kwargs):
        self.calls.append(args)
        return ''

    def test_android_owned_or_unavailable(self):
        with patch.object(s,'launch') as launch:
            for status in ('shared absent','unavailable absent'):
                s.HOST.write_text(status)
                for action in ('scan','bt-on','unknown'):
                    with self.assertRaises(s.Unavailable):
                        s.dispatch(dict(action=action),self.wifi,self.bt)
            launch.assert_not_called()
        self.assertEqual(self.calls,[])

    def test_join_validation_and_scan(self):
        for name,password in (('','password'),('é'*17,'password'),('test','a\npassword'),('test','short')):
            with self.assertRaises(s.Unavailable):s.credentials(name,password)
        self.assertEqual(dict(s.credentials('é','test-key'))['ssid'],'c3a9')
        rows='header\n'+'id\t0\t0\t[WPA2-PSK-CCMP]\tCafe\n'*2+'id\t0\t0\t[ESS]\tOpen\n'
        self.assertEqual(s.scan_rows(rows),['Cafe'])

    def test_lease_hook(self):
        hook=Path(__file__).with_name('lease.py')
        with patch.dict(os.environ,dict(lease,interface='wlan0'),clear=True):
            for event in ('bound','renew','deconfig','nak'):
                with patch.object(sys,'argv',[str(hook),event]),patch('pathlib.Path',return_value=s.LEASE):
                    runpy.run_path(str(hook))
                self.assertEqual(json.loads(s.LEASE.read_text()),lease if event in ('bound','renew') else {})

    def test_bad_lease(self):
        for bad in (dict(ip='127.0.0.1'),dict(router='192.168.5.1'),dict(dns=''),dict(lease='3'),
                    dict(dns='127.0.0.1'),dict(router='192.168.3.255'),dict(subnet='0.0.0.0')):
            with self.assertRaises(ValueError):self.wifi.route.apply({**lease,**bad})
        self.assertEqual(self.calls,[])

    def test_existing_address_or_rule(self):
        for reply in ('31990: existing','10520','inet 192.168.3.2'):
            s.ip.side_effect=lambda *args,**kw: reply if args[0]!='route' else ''
            with self.assertRaises(s.Unavailable):self.wifi.route.apply(lease)
            self.assertFalse(self.wifi.route.undo)

    def test_dhcp_renew_and_disconnect(self):
        w=self.wifi
        w.wpa=Mock()
        w.wpa.poll.return_value=None
        w.was_down=False
        w.ctrl=Mock(return_value='wpa_state=COMPLETED')
        w.joined=True
        with patch.object(s,'launch') as launch:
            launch.return_value.poll.return_value=None
            s.LEASE.write_text(json.dumps(lease))
            w.tick()
            self.assertIn('udhcpc',launch.call_args.args)
            self.assertIn('nameserver 192.168.3.1\n',s.DNS.read_text())
            self.assertEqual(self.calls[-1],('rule','add',*s.Route.rule[1:]))
            s.LEASE.write_text(json.dumps(dict(lease,lease='1800')))
            w.tick()
            self.assertEqual(self.calls[-1][:2],('address','change'))
            w.close()
        self.assertEqual([x[:2] for x in self.calls[-4:]],
                         [('rule','del'),('route','del'),('route','del'),('address','del')])
        self.assertEqual(s.DNS.read_bytes(),b'original')

    def test_partial_failure_rolls_back(self):
        def fail(*args,**kwargs):
            if args[:2]==('rule','add'):raise s.Unavailable()
            return self.ip(*args)
        s.ip.side_effect=fail
        with self.assertRaises(s.Unavailable):self.wifi.route.apply(lease)
        self.assertEqual([x[:2] for x in self.calls[-3:]],
                         [('route','del'),('route','del'),('address','del')])
        self.assertFalse(self.wifi.route.undo)
        self.assertEqual(s.DNS.read_bytes(),b'original')

    def test_bluez_startup_failure(self):
        with patch.object(s,'launch') as launch,patch.object(s,'wait_until',return_value=False):
            launch.return_value.poll.return_value=None
            with self.assertRaises(s.Unavailable):self.bt.start()
            launch.return_value.terminate.assert_called_once()
            self.assertEqual(self.bt.children,[])

if __name__=='__main__':unittest.main(verbosity=2)
