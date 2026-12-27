"""Repack the verified standalone guest for the OneOS Linux UID and native display."""
from pathlib import Path
import tarfile,sys,hashlib,io
f=Path(sys.argv[1])
with f.open('rb') as raw:
    if hashlib.file_digest(raw,'sha256').hexdigest()!='46abd206b8595689d99cd2be46656a4f55533e7a45ee76e51e32254203d89a9e':sys.exit('Wrong archive')
extra={'opt/fe/'+x:Path('guest')/x for x in ('panel.py','session.py','input.py')}
extra['opt/fe/frames-arm64']=Path('out/frames-arm64')
with tarfile.open(f,'r|gz') as old,tarfile.open(fileobj=sys.stdout.buffer,mode='w|',format=tarfile.GNU_FORMAT) as new:
    count=0
    for m in old:
        p=m.name.removeprefix('./')
        if m.name.startswith('/') or '..' in p.split('/') or m.isdev():raise ValueError(p)
        if p in extra:continue
        if p.startswith('home/pantheon/') or p=='home/pantheon':
            m.uid=m.gid=12000
        else:m.uid=m.gid=0
        m.uname=m.gname='';m.pax_headers={};m.mtime=0
        # The earlier single-UID archive was extracted with umask 077.
        # Restore guest access to binaries, libraries and data after setpriv.
        if m.uid==0 and not m.issym():
            m.mode=0o755 if m.isdir() or m.mode & 0o100 else 0o644
            if p in ('etc/shadow','etc/gshadow','etc/shadow-','etc/gshadow-'):m.mode=0o600
        m.mode &= ~0o6000
        if p in ['tmp','var/tmp']:m.mode=0o1777
        src=old.extractfile(m) if m.isfile() else None
        if src and (p in ('etc/passwd','etc/group') or p.startswith('usr/local/lib/') and p.endswith(('.py','.conf'))):
            b=src.read()
            if p=='etc/passwd':b=b.replace(b'pantheon:x:1000:1000:',b'pantheon:x:12000:12000:')
            elif p=='etc/group':b=b.replace(b'pantheon:x:1000:',b'pantheon:x:12000:')
            else:
                for pattern in [b'/run/user/1000',b'User1000',b'UInt64(1000)',b'uid!=1000']:
                    b=b.replace(pattern,pattern.replace(b'1000',b'12000'))
            m.size=len(b);src=io.BytesIO(b)
        new.addfile(m,src);count+=1
    for p,local in extra.items():
        b=local.read_bytes()
        m=tarfile.TarInfo('./'+p);m.size=len(b);m.mode=0o755 if p.endswith('arm64') else 0o644
        new.addfile(m,io.BytesIO(b))
    print('Packed',count+len(extra),'entries',file=sys.stderr)
