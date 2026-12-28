# SPDX-License-Identifier: Apache-2.0
"""Host Xvfb with authenticated, isolated display and ARM64 clients under QEMU."""
import os, subprocess as sp, sys, tempfile
from pathlib import Path
from PIL import Image

assert os.getuid()!=0
audit=[sys.executable,'gpu/frame-audit.py']
with tempfile.TemporaryDirectory() as tmp:
    t=Path(tmp)
    auth=t/'auth'
    auth.write_bytes(bytes.fromhex('ffff000000000012')+b'MIT-MAGIC-COOKIE-1'+b'\0\x10'+os.urandom(16))
    auth.chmod(0o600)
    env=dict(os.environ,XAUTHORITY=str(auth))
    r,w=os.pipe()
    xvfb=sp.Popen(['Xvfb','-displayfd',str(w),'-auth',str(auth),'-screen','0','2304x1440x24',
                   '-nolisten','tcp','-noreset','-fbdir',tmp,'-extension','GLX'],env=env,pass_fds=(w,))
    os.close(w)
    client=None
    try:
        with os.fdopen(r) as f:
            env['DISPLAY']=':'+str(int(f.readline()))
        client=sp.Popen(['qemu-aarch64','out/static-grid','--show-30s'],env=env,stdout=sp.PIPE)
        assert client.stdout.readline().startswith(b'Grid mapped')
        x=t/'Xvfb_screen0'
        x.chmod(0o600)
        y=t/'fb'
        sp.run(['qemu-aarch64','out/frames-arm64',x,y,'once'],check=True)
        sp.run(audit+['--pattern',x,y],check=True)
        assert client.poll() is None
        raw=x.read_bytes()
    finally:
        if client:
            client.terminate()
            client.wait(timeout=3)
        xvfb.terminate()
        xvfb.wait(timeout=3)
    print('PASS Xvfb and ARM64 grid -> XWD -> ARM64 native18 converter -> X4FB')
    png=t/'screen.png'
    grid=Image.frombytes('RGB',(2304,1440),raw[3232:],'raw','BGRX')
    grid.save(png)
    sp.run(audit+['--android-grid',png],check=True)
    for fault in ('black','rotated','crop','swapped'):
        im=grid.copy()
        if fault=='black':
            im.paste('black',(0,432,2304,1440))
        elif fault=='rotated':
            im=im.transpose(Image.Transpose.ROTATE_180)
        elif fault=='crop':
            im=im.crop((288,0,2304,1440)).resize(grid.size)
        else:
            im=Image.merge('RGB',tuple(reversed(im.split())))
        im.save(png)
        assert sp.run(audit+['--android-grid',png],capture_output=True).returncode==1
        print('PASS detected synthetic PNG',fault)
    # A transport-only check would accept this pair with identical missing content.
    x.write_bytes(raw[:3232+432*9216]+bytes(1008*9216))
    with y.open('r+b') as out:
        out.seek(4096+432*9216)
        out.write(b'\0\0\0\xff'*(1008*2304))
    sp.run(audit+[x,y],check=True)
    a=sp.run(audit+['--pattern',x,y],text=True,capture_output=True)
    assert a.returncode==1 and '????????' in a.stdout and '8064 of 11520' in a.stdout
    print('PASS detected matching 70% black region upstream of X4FB')
