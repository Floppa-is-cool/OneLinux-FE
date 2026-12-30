"""Non-root guest display and Pantheon supervisor. Does not manage Android."""
import os,signal,subprocess as sp,sys,time,struct,secrets,shutil
from pathlib import Path
run=Path('/run/user/12000')
def wait_for(predicate,children,seconds):
    deadline=time.monotonic()+seconds
    while not predicate():
        if (run/'stop').exists(): raise InterruptedError()
        if any(c.poll()!=None for c in children): raise RuntimeError('child exited early')
        if time.monotonic()>=deadline: raise TimeoutError('readiness')
        time.sleep(.25)
def end(p):
    if p and p.poll() is None:
        p.terminate()
        try:p.wait(6)
        except sp.TimeoutExpired:p.kill();p.wait()
def verify_home(home):
    import tempfile
    with tempfile.NamedTemporaryFile(dir=home,prefix='.oe-check-') as probe:
        probe.write(b'home')
        probe.flush()
        os.fsync(probe.fileno())

def alternate_home(run,alt):
    # The private mount is made by the host only from the verified ext4 layer.
    if alt.is_dir() and not alt.is_symlink() and os.path.ismount(alt):
        st=alt.stat()
        if st.st_uid==os.getuid() and st.st_gid==os.getgid() and st.st_mode & 0o777==0o700:
            try:verify_home(alt)
            except OSError as exc:print('OE_HOME alternate write failed',exc,flush=True)
            else:
                (run/'home-alternate').touch()
                print('OE_HOME persistent fallback verified at',alt,flush=True)
                return alt
    (run/'home-error').touch()
    home=run/'temporary-home'
    home.mkdir(mode=0o700)
    verify_home(home)
    print('OE_HOME temporary home verified. Session files disappear on exit.',flush=True)
    return home

def main():
    if os.getuid()==0 or run.stat().st_uid!=os.getuid() or run.stat().st_mode&0o077:
        raise PermissionError('non-root private runtime required')
    if any((run/k).exists() for k in ['stop','oneos_return','ready','auth','Xvfb_screen0','returned']): raise RuntimeError('stale runtime')
    os.umask(0o077)
    home=Path.home()
    if home != Path('/home/pantheon') or home.is_symlink() or home.stat().st_uid != os.getuid():
        raise PermissionError('Pantheon needs its own writable home under /home/pantheon')
    try:
        verify_home(home)
        print('OE_HOME write and sync passed', flush=True)
    except OSError as exc:
        print(f'OE_HOME write failed uid={os.getuid()} mode={home.stat().st_mode:o}: {exc}', flush=True)
        home=alternate_home(run,Path('/run/fe-home'))
        os.environ['HOME']=str(home)
        os.chdir(home)
        for key,sub in [('XDG_CACHE_HOME','.cache'),('XDG_CONFIG_HOME','.config'),
                        ('XDG_STATE_HOME','.local/state'),('XDG_DATA_HOME','.local/share')]:
            directory=home/sub
            directory.mkdir(mode=0o700,parents=True,exist_ok=True)
            os.environ[key]=str(directory)
    # Keep existing directories, links and XDG choices.
    for name in ('Desktop','Documents','Downloads','Music','Pictures','Public','Templates','Videos'):
        try:
            (home/name).mkdir(mode=0o700)
        except FileExistsError:
            pass
        except OSError as exc:
            print(f'Could not create optional home folder {name}: {exc}', file=sys.stderr)
    config=home/'.config'
    try:
        config.mkdir(mode=0o700,exist_ok=True)
        if not config.is_symlink():
            with (config/'user-dirs.dirs').open('x') as f:
                for key,name in [('DESKTOP','Desktop'),('DOCUMENTS','Documents'),('DOWNLOAD','Downloads'),('MUSIC','Music'),('PICTURES','Pictures'),('PUBLICSHARE','Public'),('TEMPLATES','Templates'),('VIDEOS','Videos')]:
                    f.write(f'XDG_{key}_DIR="$HOME/{name}"\n')
    except FileExistsError:
        pass
    except OSError as exc:
        print(f'Could not initialize optional XDG folders: {exc}', file=sys.stderr)
    x=desk=panel=frames=control=None
    def request(*_):
        # Android can already own this flag. Never truncate or change its timestamps.
        try:
            fd=os.open(run/'stop',os.O_CREAT|os.O_EXCL|os.O_NOFOLLOW|os.O_WRONLY,0o600)
        except FileExistsError:
            return
        os.close(fd)
    for sig in (signal.SIGTERM,signal.SIGINT,signal.SIGHUP):signal.signal(sig,request)
    os.environ.update(DISPLAY=':47',XAUTHORITY=str(run/'auth'),XDG_RUNTIME_DIR=str(run),
                      LIBGL_ALWAYS_SOFTWARE='1',GALLIUM_DRIVER='llvmpipe')
    fields=(b'',b'47',b'MIT-MAGIC-COOKIE-1',secrets.token_bytes(16))
    with (run/'auth').open('xb') as f:f.write(b'\xff\xff'+b''.join(struct.pack('>H',len(b))+b for b in fields))
    try:
        hz=os.environ.get('FE_HZ','60')
        if hz not in ('60','90'):raise ValueError('refresh rate')
        x=sp.Popen(['/opt/fe/bin/Xvfb',':47','-fakescreenfps',hz,'-screen','0','2304x1440x24','-nolisten','tcp','-noreset','-auth',str(run/'auth'),'-fbdir',str(run),'-extension','MIT-SHM'])
        wait_for(lambda: Path('/tmp/.X11-unix/X47').is_socket() and (run/'Xvfb_screen0').exists(),[x],40)
        sp.run(['xdpyinfo'],check=True,timeout=12,stdout=sp.DEVNULL)
        reject=sp.run(['xdpyinfo'],env={**os.environ,'XAUTHORITY':'/dev/null'},timeout=12,stdout=sp.DEVNULL)
        if not reject.returncode:raise RuntimeError('unauthorized display connection')
        print('Private ARM64 X server ready, cookie enforced',flush=True)
        frames=sp.Popen(['/tmp/fe-frames',str(run/'Xvfb_screen0'),'/tmp/fb/fb.bin','stream'])
        control=sp.Popen(['/usr/bin/python3','-B','/tmp/fe-input.py'],pass_fds=(3,4,5))
        for fd in (3,4,5):os.close(fd)
        wait_for(lambda:(run/'input-ready').is_file(),[x,control],15)
        from selector import activate
        activate(run)
        desk=sp.Popen(['/bin/sh','/tmp/fe-pantheon.sh'])
        wait_for(lambda:(run/'ready').is_file(),[x,desk,frames,control],240)
        print('Pantheon ready',flush=True)
        wait_for(lambda:(run/'panel-visible').is_file(),[x,desk,frames,control],120)
        print('OE_GPU session panel colors verified in presenter buffer',flush=True)
        (run/'desktop-online').touch()
        # Query routing locally, then perform a bounded lookup as the actual
        # desktop UID. No HTTP telemetry, addresses or network names in logs.
        if os.getenv('FE_NET')=='wifi':
            import socket
            try:
                for line in Path('/etc/resolv.conf').read_text().splitlines():
                    if not line.startswith('nameserver '):continue
                    addr=line.split()[1]
                    with socket.socket(socket.AF_INET6 if ':' in addr else socket.AF_INET,socket.SOCK_DGRAM) as sock:
                        sock.connect((addr,53))
                    print('OE_NET resolver route available',flush=True)
                    break
            except OSError as err:
                print('OE_NET resolver route errno='+str(err.errno),flush=True)
            try:
                dns=sp.run(['getent','ahosts','elementary.io'],stdout=sp.DEVNULL,stderr=sp.DEVNULL,timeout=6)
                print('OE_NET DNS '+('passed' if dns.returncode==0 else 'failed'),flush=True)
            except (OSError,sp.SubprocessError):print('OE_NET DNS unavailable or timed out',flush=True)
        sp.run(['xwininfo','-root','-tree'],stdout=(run/'windows').open('w'),timeout=8,check=True)
        def leaving():
            if (run/'stop').exists():return True
            req=run/'oneos_return'
            if req.is_symlink() or not req.is_file() or req.stat().st_size!=4:return False
            if req.read_bytes()!=b'app\n':return False
            print('Switch to One UI confirmed, ending Pantheon',flush=True)
            return True
        wait_for(leaving,[x,desk,frames,control],24*3600)
    except InterruptedError:pass
    finally:
        request()
        end(panel)
        end(control)
        end(frames)
        if desk:
            try:desk.wait(30)
            except sp.TimeoutExpired:end(desk)
        end(x)
        (run/'auth').unlink(missing_ok=True)
        (run/'desktop-online').unlink(missing_ok=True)
    if desk and desk.returncode!=0: raise RuntimeError('unclean guest exit')
    (run/'returned').touch()
    print('Display and desktop stopped',flush=True)
if __name__=='__main__':main()
