import os,subprocess as sp,secrets,struct,time
from pathlib import Path
rt=Path('/run/user/12000')
os.umask(0o077)
os.environ.update(DISPLAY=':49',XAUTHORITY='/tmp/auth',LIBGL_ALWAYS_SOFTWARE='1',GALLIUM_DRIVER='llvmpipe')
Path('/tmp/auth').write_bytes(b'\xff\xff'+b''.join(struct.pack('>H',len(b))+b for b in (b'',b'49',b'MIT-MAGIC-COOKIE-1',secrets.token_bytes(16))))
x=sp.Popen(['/opt/fe/bin/Xvfb',':49','-screen','0','2304x1440x24','-nolisten','tcp','-noreset','-auth','/tmp/auth','-extension','MIT-SHM'])
try:
 for _ in range(120):
    if Path('/tmp/.X11-unix/X49').exists():break
    time.sleep(.25)
 time.sleep(2)
 import selector
 os.environ['G_RESOURCE_OVERLAYS']=':'.join('/io/elementary/desktop/gala/shaders/'+n+'=/run/one-elementary/'+n for n in ('box-blur.frag','rounded-corners.frag'))
 # QEMU can take longer than the 30 second tablet limit.
 def run(env):
    data=sp.check_output(['/usr/bin/python3','-B','/tmp/render_check.py'],env=dict(os.environ,**env),timeout=65,text=True)
    print(data,flush=True)
    assert data.startswith('OE_RENDER ')
    return data[10:].strip()
 seen=[]
 def test(env):
    label=run(env)
    seen.append(label.lower())
    return label
 env,name=selector.choose(rt,True,test)
 assert len(seen)==2 and seen[0].startswith('virgl (') and 'llvmpipe' in seen[0] and seen[1].startswith('llvmpipe (')
 assert env['GALLIUM_DRIVER']=='llvmpipe'
 print('PASS ARM64 Mesa virpipe to GLES and llvmpipe, shader draw, GL and X11 readback, host software rejected as Xclipse',flush=True)
finally:
 x.terminate();x.wait(12)
