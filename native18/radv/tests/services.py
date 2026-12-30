"""Non-root regressions for session-only services. No host device access."""
import ast,os,runpy,shutil,subprocess as sp,tempfile
from pathlib import Path
from unittest.mock import patch

for f in Path('stage/linux').glob('fe-*.py'):ast.parse(f.read_text())
bridge=runpy.run_path('stage/linux/fe-input.py')
out=[]
kb=bridge['Keyboard'](lambda code,down:out.append((code,down)))
for code,value in [(30,1),(30,2),(30,1),(30,0),(114,1),(115,1),(116,1),(42,1)]:
    kb.event(1,code,value)
kb.event(0,3,0)
kb.event(1,30,1)
kb.event(0,0,0)
kb.event(1,28,1)
kb.release()
assert out==[(38,True),(38,False),(50,True),(50,False),(36,True),(36,False)]
for keys,expected in [(range(1,70),True),([114,115,116],False)]:
    mask=sum(1<<n for n in keys).to_bytes(96,'little')
    with patch('fcntl.ioctl',return_value=mask):assert bridge['keyboard_caps'](5)==expected
print('PASS keyboard eligibility, evdev mapping, duplicate/repeat, power/volume exclusion, resync and release')

stage=Path('stage/guest_start.sh').read_text()
assert 'FE_HZ="$2"' in Path('stage/linux/session-inner.sh').read_text()
assert '"$FE_GPU" "$ONEOS_HZ" "$net"' in stage
assert 'X400_HZ=$ONEOS_HZ' in stage
assert "'-fakescreenfps',hz" in Path('stage/linux/fe-session.py').read_text()
with tempfile.TemporaryDirectory() as work:
    d=Path(work)
    (d/'etc').mkdir()
    (d/'etc/resolv.conf').touch()
    shim=d/'tool'
    shim.write_text('#!/bin/sh\ncase "$1" in mount) exit 0;; *) exec "$@";; esac\n')
    shim.chmod(0o700)
    env=dict(os.environ,BB=str(shim),R=work,OE=work,LOGDIR=work)
    fragment='case "$'+'{FE_DNS:-none}"'
    dns='set -eu\n'+fragment+stage.split(fragment,1)[1].split('\nesac',1)[0]+'\nesac\necho "$net"'
    def check(arg):
        return sp.run(['sh','-c',dns],env=dict(env,FE_DNS=arg),text=True,capture_output=True)
    for reason in ('none','unvalidated','private','vpn','interface','nodns'):
        assert check(reason).stdout.strip()==reason and not (d/'resolver').exists()
    for arg in ('bad;cmd','1.2.3.4\nnameserver 9','1,2,3,4','1,,2'):
        assert check(arg).returncode
    addresses=['192.0.2.1','2001:db8::1','192.0.2.2']
    assert check(','.join(addresses)).stdout.strip()=='wifi'
    assert (d/'resolver').read_text().splitlines()==['nameserver '+a for a in addresses]+['options timeout:2 attempts:2']
    print('PASS mocked Wi-Fi resolver handoff, IPv4/IPv6, private DNS and VPN exclusions, malformed inputs')
    report=Path('gpu/session-report').read_text().split('exit 0 ;;')[0]
    (d/'session-inner.log').write_text('PRIVATE\nOE_FRAME publisher target\nOE_NET route\nOE_AUDIO sink\nOE_INPUT external\n')
    (d/'display.log').write_text('PRIVATE\nX520_TIMING content_frames=120 submit_fps=TEST\n')
    lines=sp.check_output(['sh','-c',report],env=env,text=True).splitlines()
    assert len(lines)==5 and lines[-1].startswith('X520_TIMING ') and all('PRIVATE' not in l for l in lines)
    print('PASS selected rate forwarded to Xvfb, publisher and presenter, filtered session summary')
    root=Path(os.environ['ROOT'])
    for xml in ('org.gnome.desktop.interface','org.gnome.desktop.background','io.elementary.desktop.wingpanel.power'):
        path=root/'usr/share/glib-2.0/schemas'/(xml+'.gschema.xml')
        shutil.copy(path,d)
    shutil.copy(root/'usr/share/glib-2.0/schemas/org.gnome.desktop.enums.xml',d)
    settings=[n.value for n in ast.walk(ast.parse(Path('stage/linux/fe-desktop.py').read_text())) if isinstance(n,ast.Constant) and isinstance(n.value,str) and '[org.gnome.desktop.' in n.value]
    (d/'99-oe.gschema.override').write_text(''.join(sorted(settings,key=len,reverse=True)))
    sp.run(['glib-compile-schemas','--strict',work],check=True)
    assert sp.check_output(['gsettings','--schemadir',work,'get','org.gnome.desktop.interface','enable-animations'],env=dict(env,GSETTINGS_BACKEND='memory')).strip()==b'false'
    print('PASS temporary Gala animation default compiled against image schemas with memory backend')
