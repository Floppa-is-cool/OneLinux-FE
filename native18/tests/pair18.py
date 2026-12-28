"""Audit exactly the trial APK, staged files, upstream switcher inputs and external image."""
from pathlib import Path
import hashlib,sys,zipfile
apk,image,upstream=map(Path,sys.argv[1:])
def digest(b):return hashlib.sha256(b).hexdigest()
with zipfile.ZipFile(apk) as z:
    assert z.testzip() is None
    assert not any(n.endswith(('.raw','.img','.erofs')) for n in z.namelist())
    table=z.read('assets/stage.sha256')
    helper=z.read('assets/root/oneos_linux_root.sh').decode()
    assert 'INDEX='+digest(table) in helper
    assert (Path('app-linux/app/src/main/assets/root/oneos_linux_root.sh').read_text()==helper)
    with image.open('rb') as f:assert 'IMAGE='+hashlib.file_digest(f,'sha256').hexdigest() in helper
    for line in table.decode().splitlines():
        sha,name=line.split('  ')
        path='assets/x520/'+name
        if path in z.namelist():
            content=z.read(path)
            assert content==Path('stage',name).read_bytes(),name
        else:content=(upstream/'switcher/assets'/name).read_bytes()
        assert digest(content)==sha,name
    print('PASS APK ZIP integrity, no OS images, root helper, external image and',len(table.splitlines()),'stage hashes')
