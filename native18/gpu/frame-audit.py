"""Read-only comparison of native18 static Xvfb and X4FB frames. No pixel export."""
import argparse
import struct
from pathlib import Path

W,H=2304,1440
SIZE=W*H*4
XWD=(160,7,2,24,W,H,0,0,32,0,32,32,4*W,4,0xff0000,0xff00,0xff,8,256,256,W,H)

def snapshot(path, offset):
    with path.open('rb') as f:
        data=f.read(offset+SIZE+1)
    if len(data)!=offset+SIZE:
        raise ValueError('Unexpected frame length for '+str(path))
    return data

def audit(xwd,fb):
    x=snapshot(xwd,3232)
    if struct.unpack_from('>22I',x)!=XWD:
        raise ValueError('XWD layout differs from native18 TrueColor')
    y=snapshot(fb,4096)
    header=struct.unpack_from('<5I12xQ',y)
    if header[:5]!=(0x42463458,W,H,9216,5) or not header[5]:
        raise ValueError('Invalid X4FB dimensions, pitch, BGRA or sequence')
    if x!=snapshot(xwd,3232) or y!=snapshot(fb,4096):
        raise ValueError('Moving frame. Use a static scene or saved pair')
    print('2304x1440 BGRA pitch=9216 seq=',header[5])
    mismatch=0
    for row in range(6):
        tiles=[]
        for col in range(8):
            src=dst=bad=alpha=0
            for line in range(row*240,(row+1)*240):
                i=4*(line*W+col*288)
                a=x[3232+i:3232+i+1152]
                b=y[4096+i:4096+i+1152]
                alpha+=288-b[3::4].count(255)
                for channel in range(3):
                    u,v=a[channel::4],b[channel::4]
                    src+=288-u.count(0)
                    dst+=288-v.count(0)
                    if u!=v: bad+=sum(m!=n for m,n in zip(u,v))
            mismatch+=bad+alpha
            tiles.append('!' if bad or alpha else '#' if src and dst else '.')
        print(''.join(tiles))
    print('Matching nonblack #   matching black .   different !   channel errors',mismatch)
    return int(bool(mismatch))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('xwd',type=Path,nargs='?',default=Path('/run/user/12000/Xvfb_screen0'))
    parser.add_argument('fb',type=Path,nargs='?',default=Path('/tmp/fb/fb.bin'))
    args=parser.parse_args()
    raise SystemExit(audit(args.xwd,args.fb))
