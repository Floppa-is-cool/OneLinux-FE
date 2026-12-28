import os,subprocess as sp, socket, time,struct,sys
from pathlib import Path
sock=Path('out/glrun/virgl')
def server(client,gles=False):
 p=sp.Popen(['bash','tests/bridge-host']+(['--use-gles'] if gles else []))
 try:
    for _ in range(60):
        if sock.is_socket() and p.poll() is None:time.sleep(.25);break
        time.sleep(.05)
    assert p.poll() is None
    client()
 finally:
    if p.poll() is None:p.terminate()
    p.wait(timeout=5)
    if sock.is_socket():sock.unlink()
def readback():
 with socket.socket(socket.AF_UNIX) as s:
    s.settimeout(8);s.connect(str(sock))
    def msg(t,*args):
        s.sendall(struct.pack('<'+'I'*(2+len(args)),len(args),t,*args))
    s.sendall(struct.pack('<II',4,8)+b'FE13')
    msg(2,1,2,67,10,4,4,1,1,0,0)
    msg(6,0x50801,1,1,67,0,0,0x30005,1,0,1)
    for rgb in [(1,0,1),(0,1,0)]:
        msg(6,0x80007,4,*[v*0x3f800000 for v in (*rgb,1)],0,0,0)
        msg(4,1,0,16,64,0,0,0,4,4,1,64)
        buf=s.recv(64,socket.MSG_WAITALL)
        assert buf==bytes([v*255 for v in (*rgb,1)])*16,buf.hex()
 print('PASS VirGL render target, two clears and 32 verified pixels')
if __name__=='__main__':server(readback,'--gles' in sys.argv)
