import json, tempfile, subprocess
from pathlib import Path
with tempfile.TemporaryDirectory() as tmp:
    root=Path(tmp)
    def sample():
        subprocess.run(['sh','-ec','. ./guest/status.sh; OE=$1; snapshot "$1"','test',tmp],check=True)
        return json.loads((root/'battery.json').read_text())
    assert sample()==dict(percentage=None,status='UNKNOWN',wlan='unknown',bluetooth='unknown')
    def put(name,value):
        f=root/name
        f.parent.mkdir(parents=True,exist_ok=True)
        f.write_text(value+'\n')
    put('net/wlan0/operstate','up')
    put('rfkill/rfkill2/type','bluetooth')
    put('rfkill/rfkill2/state','1')
    for n,state in [(100,'Full'),(12,'Charging'),(0,'Discharging'),(55,'Not charging')]:
        put('power_supply/battery/capacity',str(n))
        put('power_supply/battery/status',state)
        assert sample()==dict(percentage=n,status=state.upper().replace(' ','_'),wlan='up',bluetooth='unblocked')
    put('power_supply/battery/capacity','101')
    put('rfkill/rfkill2/state','0')
    assert sample()['percentage'] is None and sample()['bluetooth']=='blocked'
    print('PASS absent, charging, discharging, full, blocked, invalid and atomic status replacement')
