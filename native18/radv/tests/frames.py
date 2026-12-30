"""ARM64 staged publisher with a synthetic XWD screen. No FPS inference."""
import mmap,os,struct,subprocess as sp,tempfile,time
from pathlib import Path

w,h=2304,1440
offset=160+256*12
size=w*h*4
lib=Path(os.environ['ROOT'])/'usr/lib/aarch64-linux-gnu'
command=['qemu-aarch64',lib/'ld-linux-aarch64.so.1','--library-path',lib,'stage/linux/fe-frames']
header=(160,7,2,24,w,h,0,0,32,0,32,32,4*w,4,0xff0000,0xff00,0xff,8,256,256,w,h)
def wait_for(test):
    deadline=time.monotonic()+10
    while not test():
        assert time.monotonic()<deadline,'publisher timeout'
        time.sleep(.02)
with tempfile.TemporaryDirectory() as folder:
    tmp=Path(folder)
    source=tmp/'Xvfb_screen0'
    source.touch(mode=0o600)
    with source.open('r+b') as f:
        f.truncate(size+offset)
        src=mmap.mmap(f.fileno(),0)
    src[:88]=struct.pack('>22I',*header)
    struct.pack_into('>I',src,48,w*4+4)
    assert sp.run(command+[source,tmp/'invalid','once']).returncode==66
    assert not (tmp/'invalid').exists()
    src[:88]=struct.pack('>22I',*header)
    print('PASS wrong XWD stride rejected before opening output')
    for hz in ('60','90'):
        dst=tmp/hz
        proc=sp.Popen(command+[source,dst,'stream'],env=dict(os.environ,FE_HZ=hz),stderr=sp.PIPE,stdout=sp.PIPE)
        try:
            wait_for(lambda:dst.exists() and dst.stat().st_size==4096+size)
            with dst.open('rb') as f:
                out=mmap.mmap(f.fileno(),0,access=mmap.ACCESS_READ)
            wait_for(lambda:int.from_bytes(out[32:40],'little')==1)
            assert struct.unpack_from('<5I',out)==(0x42463458,w,h,w*4,5)
            src[offset+3]^=0x40
            time.sleep(.25)
            assert int.from_bytes(out[32:40],'little')==1
            for i in [*range(17),w-1,w,w*h-1]:
                src[offset+4*i]^=0x7f
            def matches():
                return all(out[4096+4*i:4100+4*i]==src[offset+4*i:offset+4*i+3]+b'\xff'
                           for i in [*range(17),w-1,w,w*h-1])
            wait_for(matches)
            assert int.from_bytes(out[32:40],'little')>=2
            out.close()
        finally:
            proc.terminate()
            _,log=proc.communicate(timeout=10)
        assert not proc.returncode and ('target_hz='+hz+' ').encode() in log
        print('PASS ARM64',hz,'Hz request, alpha-only changes ignored, dirty lanes, row boundary and last pixel')
    src.close()
