"""Frame producer under ARM emulation and synthetic Linux evdev traces."""
import sys, tempfile, struct, os, subprocess as sp
from pathlib import Path
sys.path.insert(0,str(Path('guest').resolve()))
import input as ev
assert ev.landscape(0,0,(0,100),(0,200))==(0,1439)
assert ev.landscape(101,201,(0,100),(0,200))==(2303,0)
for pen in [True,False]:
 p=ev.Pointer(pen,(0,100),(0,200))
 p.event(3,0 if pen else 53,100)
 p.event(3,1 if pen else 54,0)
 p.event(*( (1,330,1) if pen else (3,57,1) ))
 assert p.event(0,0,0)==(0,0,1)
 if pen:
  p.event(1,331,1)
  assert p.event(0,0,0)==(0,0,3)
 else:
  p.event(3,47,1);p.event(3,53,0)
  assert p.event(0,0,0)==(0,0,1)
  p.event(3,47,0)
 p.event(*( (1,330,0) if pen else (3,57,-1) ))
 assert p.event(0,0,0)==(0,0,0)
 try:p.event(0,3,0)
 except IOError:pass
 else:raise AssertionError()
print('PASS landscape, touch primary slot, stylus click, barrel, release, loss of sync')
with tempfile.TemporaryDirectory() as w:
 x=Path(w,'screen');y=Path(w,'fb.bin')
 with x.open('xb') as f:
  f.write(struct.pack('>22I',160,7,2,24,2304,1440,0,0,32,0,32,32,4*2304,4,0xff0000,0xff00,0xff,8,256,256,2304,1440))
  f.seek(3232);f.write(b'\x11\x22\x33\0');f.truncate(3232+4*2304*1440)
 x.chmod(0o600)
 def test(code):
  assert sp.run(['qemu-aarch64','out/frames-arm64',x,y,'once']).returncode==code
 test(0)
 b=y.read_bytes()
 assert len(b)==4096+4*2304*1440
 assert struct.unpack_from('<5I12xQ',b)==(0x42463458,2304,1440,9216,5,1)
 assert b[4096:4100]==b'\x11\x22\x33\xff'
 audit=[sys.executable,"gpu/frame-audit.py",x,y]
 sp.run(audit,check=True)
 with y.open("r+b") as f:
  f.seek(-4,2); f.write(b"\x01\x00\x00\xff")
 result=sp.run(audit,capture_output=True,text=True)
 assert result.returncode==1 and ".......!" in result.stdout
 print("PASS static frame audit includes bottom right pixel")
 test(67)
 x.chmod(0o644);test(65)
 x.chmod(0o600)
 with x.open('r+b') as f:f.write(bytes(88))
 test(66)
 print('PASS X4FB 2304x1440 header, sequence, BGRA, overwrite refusal, public and corrupt XWD refused')
