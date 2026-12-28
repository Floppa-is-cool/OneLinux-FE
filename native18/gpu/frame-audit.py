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

def swatch(col,row):
    return 32+28*col,32+36*row,208 if (col+row)%2 else 48

def android_grid(path):
    # Only for a locally supplied, full landscape grid screenshot.
    from PIL import Image
    with Image.open(path,formats=['PNG']) as image:
        w,h=image.size
        if w*5!=h*8 or w<320 or w>4096:
            raise ValueError('Expected an uncropped landscape 16:10 grid PNG')
        rgb=image.convert('RGB')
    print('Android PNG',w,h,'sampled grid')
    bad=0
    for row in range(6):
        tiles=[]
        for col in range(8):
            want=swatch(col,row)
            errors=0
            for dy in (1,5,9):
                for dx in (1,5,9):
                    got=rgb.getpixel(((col*10+dx)*w//80,(row*10+dy)*h//60))
                    errors+=max(abs(a-b) for a,b in zip(want,got))>10
            tiles.append('!' if errors else '#')
            bad+=errors
        print(''.join(tiles))
    print('Android sample mismatches',bad,'of 432')
    return int(bool(bad))

def audit(xwd,fb,pattern=False):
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
    mismatch=grid_errors=0
    for row in range(6):
        tiles=[]
        for col in range(8):
            src=dst=bad=alpha=wrong=0
            bgra=bytes((*reversed(swatch(col,row)),255))*288
            for line in range(row*240,(row+1)*240):
                i=4*(line*W+col*288)
                a=x[3232+i:3232+i+1152]
                b=y[4096+i:4096+i+1152]
                if pattern and b!=bgra:
                    wrong+=1
                alpha+=288-b[3::4].count(255)
                for channel in range(3):
                    u,v=a[channel::4],b[channel::4]
                    src+=288-u.count(0)
                    dst+=288-v.count(0)
                    if u!=v: bad+=sum(m!=n for m,n in zip(u,v))
            mismatch+=bad+alpha
            grid_errors+=wrong
            tiles.append('!' if bad or alpha else '?' if wrong else '#' if src and dst else '.')
        print(''.join(tiles))
    print('Matching nonblack #   matching black .   different !   channel errors',mismatch)
    if pattern:
        print('X4FB grid mismatched tile rows',grid_errors,'of',H*8,'  ? means matching transport with wrong content')
    return int(bool(mismatch or grid_errors))

if __name__=='__main__':
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('xwd',type=Path,nargs='?',default=Path('/run/user/12000/Xvfb_screen0'))
    parser.add_argument('fb',type=Path,nargs='?',default=Path('/tmp/fb/fb.bin'))
    group=parser.add_mutually_exclusive_group()
    group.add_argument('--pattern',action='store_true',help='Require every X4FB pixel to match static-grid')
    group.add_argument('--android-grid',type=Path,metavar='PNG',help='Check a separate static-grid screenshot locally with Pillow')
    args=parser.parse_args()
    if args.android_grid:
        raise SystemExit(android_grid(args.android_grid))
    raise SystemExit(audit(args.xwd,args.fb,args.pattern))
