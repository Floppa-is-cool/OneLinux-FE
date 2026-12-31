"""One session only. Accept a fixed set of actions from the Pantheon uid.
Never read Android pairing data, stored profiles or system control sockets.
"""
import contextlib, ipaddress, json, os, re, signal, socket, struct
import subprocess as sp
import sys, time
from pathlib import Path

KIT=Path('/tmp/fe-radio')
RUN=Path('/run/fe-radio')
PRIV=RUN/'private'
LEASE=PRIV/'lease'
DNS=Path('/run/one-elementary/resolver')
HOST=RUN/'host'
USER=12000
ENV=dict(PATH='/usr/sbin:/usr/bin:/bin',HOME=str(PRIV),LANG='C',
         LD_LIBRARY_PATH=str(KIT),STATE_DIRECTORY=str(PRIV/'bluez'),
         CONFIGURATION_DIRECTORY=str(KIT),
         DBUS_SYSTEM_BUS_ADDRESS='unix:path='+str(RUN/'bluebus'))
class Unavailable(Exception):pass

def log(msg):
    print('OE_NET '+msg,flush=True)

def launch(*args):
    return sp.Popen(args,stdin=sp.DEVNULL,stdout=sp.DEVNULL,stderr=sp.DEVNULL,
                    env=ENV,cwd=PRIV,close_fds=True)

def stop(p):
    if p and p.poll() is None:
        p.terminate()
        try:p.wait(timeout=1)
        except sp.TimeoutExpired:
            p.kill()
            p.wait()

def wait_until(test,seconds=4):
    until=time.monotonic()+seconds
    while time.monotonic()<until:
        if test():return True
        time.sleep(.1)
    return False

def ip(*args,optional=False):
    p=sp.run([KIT/'ip','-4',*args],env=ENV,cwd=PRIV,stdout=sp.PIPE,stderr=sp.DEVNULL,
             timeout=3,stdin=sp.DEVNULL,text=True)
    if p.returncode and not optional:raise Unavailable('Kernel rejected Wi-Fi network configuration')
    return p.stdout

def addr(value):
    a=ipaddress.IPv4Address(value)
    if a.is_multicast or a.is_loopback or a.is_unspecified or a.is_reserved or a.is_link_local:
        raise ValueError('invalid address')
    return str(a)

def lease_fields(record):
    local=addr(record['ip'])
    network=ipaddress.IPv4Network((local,record['subnet']),strict=False)
    gateway=addr(record['router'].split()[0])
    if not 1<=network.prefixlen<=30 or gateway==local:raise ValueError()
    for host in (gateway,local):
        a=ipaddress.IPv4Address(host)
        if a not in network or a in (network.network_address,network.broadcast_address):raise ValueError()
    dns=[addr(item) for item in record['dns'].split()[:3]]
    if not dns:raise ValueError()
    lifetime=min(int(record['lease']),86400)
    if lifetime<10:raise ValueError()
    return f'{local}/{network.prefixlen}',str(network),gateway,dns,str(lifetime)

class Route:
    # Only for a newly associated, otherwise unaddressed interface.
    # After Android's ordinary policy rules, before the final unreachable rule.
    rule=('rule','priority','31990','uidrange','12000-12000','lookup','10520')
    def __init__(self):
        self.undo=[]
        self.original=None
        self.current=None
    def add(self,args,extra=()):
        ip(args[0],'add',*args[1:],*extra)
        self.undo.append(args)
    def clear(self):
        while self.undo:
            args=self.undo.pop()
            with contextlib.suppress(OSError,sp.SubprocessError,Unavailable):
                ip(args[0],'del',*args[1:],optional=True)
        if self.original is not None:
            DNS.write_bytes(self.original)
            self.original=None
        self.current=None
    def apply(self,data):
        local,network,gateway,dns,lifetime=lease_fields(data)
        lifetime_opt=('valid_lft',lifetime,'preferred_lft',lifetime,'noprefixroute')
        key=(local,network,gateway,dns)
        if self.current==key:
            ip('address','change',local,'dev','wlan0',*lifetime_opt)
            return
        self.clear()
        rules=ip('rule','show')
        if ('10520' in rules or '31990:' in rules or ip('route','show','table','10520',optional=True)
            or ip('address','show','dev','wlan0').find('inet ')>=0):
            raise Unavailable('Wi-Fi already managed or routing slot busy')
        self.original=DNS.read_bytes()
        try:
            self.add(('address',local,'dev','wlan0'),lifetime_opt)
            self.add(('route',network,'dev','wlan0','table','10520'))
            self.add(('route','default','via',gateway,'dev','wlan0','table','10520'))
            self.add(self.rule)
            DNS.write_text(''.join('nameserver '+d+'\n' for d in dns)+'options timeout:2 attempts:2\n')
            self.current=key
        except Exception:
            self.clear()
            raise

def credentials(ssid,password):
    if not isinstance(ssid,str) or not 1<=len(ssid.encode())<=32:raise Unavailable('Enter a Wi-Fi name')
    if not isinstance(password,str) or not re.fullmatch(r'[ -~]{8,63}',password):
        raise Unavailable('WPA2 Personal needs 8–63 printable ASCII characters')
    # One datagram per field. No config file, shell, command-line password or logging.
    return [('ssid',ssid.encode().hex()),('key_mgmt','WPA-PSK'),('proto','RSN'),
            ('psk','"'+password+'"'),('scan_ssid','1')]

def scan_rows(text):
    rows=[]
    for line in text.splitlines()[1:]:
        cols=line.split('\t',4)
        if len(cols)!=5 or 'WPA2-PSK' not in cols[3]:continue
        name=cols[4]
        if name and '\\' not in name and name.isprintable() and name not in rows:
            rows.append(name)
    return rows[:48]

class Wifi:
    def __init__(self):
        self.wpa=self.dhcp=None
        self.route=Route()
        self.status='Idle'
        self.joined=False
        self.deadline=0
    def ctrl(self,text):
        with socket.socket(socket.AF_UNIX,socket.SOCK_DGRAM) as s:
            path=PRIV/'client'
            path.unlink(missing_ok=True)
            s.settimeout(2)
            s.bind(str(path))
            s.connect(str(PRIV/'ctrl/wlan0'))
            s.send(text.encode())
            response=s.recv(65535).decode('utf-8','replace').rstrip('\n')
        if response.startswith(('FAIL','UNKNOWN')):raise Unavailable('Wi-Fi command rejected')
        return response
    def start(self):
        if self.wpa and self.wpa.poll() is None:return
        if self.wpa:self.close()
        if 'wifi' not in HOST.read_text().split() or not DNS.is_file():raise Unavailable('Wi-Fi unavailable or managed by One UI')
        if 'inet ' in ip('address','show','dev','wlan0'):
            raise Unavailable('Existing Wi-Fi address retained')
        link=sp.check_output([KIT/'ip','link','show','dev','wlan0'],env=ENV,cwd=PRIV,
                             stderr=sp.DEVNULL,text=True,timeout=3)
        self.was_down='<' in link and 'UP' not in link.split('<',1)[1].split('>')[0].split(',')
        self.wpa=launch(KIT/'wpa_supplicant','-i','wlan0','-Dnl80211','-C',PRIV/'ctrl','-qq')
        if not wait_until(lambda:(PRIV/'ctrl/wlan0').is_socket()) or self.wpa.poll() is not None:
            self.close()
            raise Unavailable('wlan0 did not accept the Linux Wi-Fi service')
        self.status='Wi-Fi ready'
    def connect(self,ssid,password):
        fields=credentials(ssid,password)
        self.start()
        self.disconnect()
        net=self.ctrl('ADD_NETWORK')
        if not net.isdecimal():raise Unavailable('Cannot create Wi-Fi profile')
        try:
            for field,value in fields:self.ctrl('SET_NETWORK '+net+' '+field+' '+value)
            self.ctrl('SELECT_NETWORK '+net)
        except Exception:
            self.disconnect()
            raise
        self.status='Joining Wi-Fi…'
        self.joined=True
        self.deadline=time.monotonic()+35
    def disconnect(self):
        self.joined=False
        stop(self.dhcp)
        self.dhcp=None
        self.route.clear()
        LEASE.unlink(missing_ok=True)
        if self.wpa and self.wpa.poll() is None:
            self.ctrl('DISCONNECT')
            self.ctrl('REMOVE_NETWORK all')
        self.status='Disconnected'
    def tick(self):
        if not self.joined:return
        if not self.wpa or self.wpa.poll() is not None:raise Unavailable('Wi-Fi service stopped')
        if 'wpa_state=COMPLETED' not in self.ctrl('STATUS').splitlines():
            if self.dhcp or time.monotonic()>self.deadline:raise Unavailable('Wi-Fi disconnected or connection timed out')
            return
        if self.dhcp is None:
            self.status='Obtaining an IPv4 address…'
            self.dhcp=launch(KIT/'busybox','udhcpc','-f','-n','-R','-i','wlan0','-t','5','-T','3','-s',KIT/'lease.py')
        if self.dhcp.poll() is not None:raise Unavailable('No DHCP lease')
        if LEASE.is_file():
            record=json.loads(LEASE.read_text())
            LEASE.unlink()
            if record:
                self.route.apply(record)
                self.status='Wi-Fi connected · IPv4 and DNS configured'
                log('Wi-Fi associated, DHCP configured')
            elif self.route.current:raise Unavailable('Wi-Fi lease expired')
    def close(self):
        try:
            with contextlib.suppress(OSError,Unavailable):self.disconnect()
        finally:
            stop(self.wpa)
            if self.wpa and self.was_down:ip('link','set','dev','wlan0','down',optional=True)
            self.wpa=None

class Bluetooth:
    def __init__(self):
        self.children=[]
    def spawn(self,*args):
        p=launch(*args)
        self.children.append(p)
        return p
    def start(self):
        if self.children and all(p.poll() is None for p in self.children):return
        self.close()
        devices=HOST.read_text().split()
        if 'hci' not in devices and 'h4' not in devices:
            raise Unavailable('No idle supported Bluetooth controller')
        try:
            if 'h4' in devices:
                pty=PRIV/'h4.pty'
                pty.unlink(missing_ok=True)
                bridge=self.spawn('/usr/bin/python3','-I','-B',KIT/'btbridge.py',
                    '--device',PRIV/'h4','--pty-file',pty,'--open-now')
                if not wait_until(pty.is_file):raise Unavailable('Bluetooth relay unavailable')
                name=pty.read_text().strip()
                if not re.fullmatch('/dev/pts/[0-9]+',name) or bridge.poll() is not None:
                    raise Unavailable('Bluetooth transport unavailable')
                self.spawn(KIT/'btattach','-B',name,'-P','h4')
                time.sleep(.8)
            bus=RUN/'bluebus'
            bus.unlink(missing_ok=True)
            self.spawn('/usr/bin/dbus-daemon','--config-file='+str(KIT/'bus.conf'),'--nofork','--nopidfile')
            if not wait_until(bus.is_socket):raise Unavailable('BlueZ bus unavailable')
            os.chown(bus,0,USER)
            os.chmod(bus,0o660)
            self.spawn(KIT/'bluetoothd','-n','-f',KIT/'main.conf','-P','network,sap')
            time.sleep(.7)
            if any(p.poll() is not None for p in self.children):
                raise Unavailable('Bluetooth transport or BlueZ rejected by kernel')
            log('BlueZ started')
        except Exception:
            self.close()
            raise
    def close(self):
        for p in reversed(self.children):stop(p)
        self.children.clear()

def dispatch(req,wifi,bt):
    action=req.get('action')
    if action=='scan':
        wifi.start()
        try:wifi.ctrl('SCAN')
        except Unavailable:pass # May already be scanning.
        return {'wait':True}
    if action=='results':
        if not wifi.wpa:raise Unavailable('Start Wi-Fi first')
        return {'names':scan_rows(wifi.ctrl('SCAN_RESULTS'))}
    if action=='join':wifi.connect(req.get('ssid'),req.get('password'))
    elif action=='wifi-off':wifi.close()
    elif action=='bt-on':bt.start()
    elif action=='bt-off':bt.close()
    elif action!='status':raise Unavailable('Unknown action')
    return {'wifi':wifi.status,'owned':wifi.wpa is not None,'blue':bool(bt.children),
            'available':HOST.read_text().split()}

def serve(client,wifi,bt):
    client.settimeout(.75)
    _,uid,_=struct.unpack('3i',client.getsockopt(socket.SOL_SOCKET,socket.SO_PEERCRED,12))
    if uid!=USER:return
    try:
        req=json.loads(client.recv(1025))
        if not isinstance(req,dict):return
        reply=dispatch(req,wifi,bt)
    except Unavailable as e:
        log('Radio request refused · '+str(e))
        reply={'error':str(e)}
    except Exception:reply={'error':'Radio request failed'}
    client.sendall(json.dumps(reply).encode())

def main():
    if os.getuid()!=0 or not PRIV.is_dir():raise SystemExit(1)
    os.umask(0o077)
    wifi,bt=Wifi(),Bluetooth()
    (PRIV/'bluez').mkdir(mode=0o700,exist_ok=True)
    (PRIV/'ctrl').mkdir(mode=0o700,exist_ok=True)
    def finish(*_):raise SystemExit(0)
    signal.signal(signal.SIGTERM,finish)
    with socket.socket(socket.AF_UNIX,socket.SOCK_SEQPACKET) as server:
        endpoint=RUN/'control'
        server.bind(str(endpoint))
        os.chown(endpoint,0,USER)
        os.chmod(endpoint,0o660)
        server.listen(4)
        log('Radio controls ready')
        server.settimeout(.3)
        tick=0
        try:
            while not (RUN/'stop').exists():
                if time.monotonic()>=tick:
                    tick=time.monotonic()+1
                    try:wifi.tick()
                    except Exception as e:
                        wifi.close()
                        wifi.status=str(e) if isinstance(e,Unavailable) else 'Wi-Fi network configuration failed'
                        log('Linux Wi-Fi stopped · '+wifi.status)
                try:
                    client,_=server.accept()
                    with client:serve(client,wifi,bt)
                except (TimeoutError,ConnectionError):pass
        finally:
            try:wifi.close()
            finally:bt.close()

if __name__=='__main__':main()
