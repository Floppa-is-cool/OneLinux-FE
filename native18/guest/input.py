"""OneOS landscape XTest bridge. Only receives pre-opened touchscreen and pen."""
import os,ctypes as c,struct,fcntl,select
from pathlib import Path
EVENT=struct.Struct('llHHi')
def axis(fd,code):
    a=struct.unpack('6i',fcntl.ioctl(fd,0x80184540+code,bytes(24)))
    if a[2]<=a[1]:raise ValueError('axis unavailable')
    return a[1:3]
def scale(v,r,size):
    return min(size-1,max(0,round((v-r[0])*(size-1)/(r[1]-r[0]))))
def landscape(x,y,rx,ry):
    return scale(y,ry,2304),1439-scale(x,rx,1440)
class Pointer:
    def __init__(self,pen,rx,ry):
        self.pen=pen;self.rx=rx;self.ry=ry
        self.slot=0;self.primary=None;self.slots={};self.coords={};self.down=False;self.barrel=False;self.pos=[None,None]
    def event(self,t,k,v):
        if (t,k)==(0,3):raise IOError('lost input sync')
        if self.pen:
            if t==1 and k==330:self.down=bool(v)
            if t==1 and k==331:self.barrel=bool(v)
            if t==3 and k in (0,1):self.pos[k]=v
        elif t==3:
            if k==47:self.slot=v
            if k==57 and v>=0:
                if not 0<=self.slot<64:raise IOError('invalid slot')
                if self.primary is None and not self.slots:
                    self.primary=self.slot
                    self.pos=self.coords.setdefault(self.slot,[None,None])
                    self.down=True
                self.slots[self.slot]=True
            if k in (53,54) and 0<=self.slot<64:
                self.coords.setdefault(self.slot,[None,None])[k-53]=v
            if self.slot==self.primary:
                if k==57 and v<0:
                    self.down=False
                    self.primary=None

            if k==57 and v<0:self.slots.pop(self.slot,None)
        if t==0 and k==0 and None not in self.pos:
            return (*landscape(*self.pos,self.rx,self.ry),(3 if self.barrel else 1) if self.down else 0)
def main():
    if os.getuid()!=12000 or os.environ.get('DISPLAY')!=':47':raise PermissionError()
    lib=c.CDLL('libX11.so.6');xt=c.CDLL('libXtst.so.6')
    lib.XOpenDisplay.restype=c.c_void_p
    d=c.c_void_p(lib.XOpenDisplay(None))
    if not d:raise RuntimeError('X11 unavailable')
    devices={}
    for fd,pen,name in [(3,False,b'sec_touchscreen'),(4,True,b'sec_e-pen')]:
        if fcntl.ioctl(fd,0x80404506,bytes(64)).split(b'\0')[0]!=name:raise IOError('input mismatch')
        i=0 if pen else 53
        devices[fd]=Pointer(pen,axis(fd,i),axis(fd,i+1))
    Path('/run/user/12000/input-ready').touch()
    held=owner=0
    try:
        while True:
            for fd in select.select(list(devices),[],[])[0]:
                data=os.read(fd,EVENT.size*64)
                if not data:raise IOError('input closed')
                for _,_,t,k,v in EVENT.iter_unpack(data):
                    e=devices[fd].event(t,k,v)
                    if e is None or (owner and fd!=owner):continue
                    x,y,button=e
                    if not xt.XTestFakeMotionEvent(d,-1,x,y,0):raise IOError('motion')
                    if held!=button:
                        if held:xt.XTestFakeButtonEvent(d,held,0,0)
                        if button:xt.XTestFakeButtonEvent(d,button,1,0)
                        held,owner=button,fd if button else 0
                    lib.XFlush(d)
    finally:
        if held:xt.XTestFakeButtonEvent(d,held,0,0)
        lib.XCloseDisplay(d)
if __name__=='__main__':main()
