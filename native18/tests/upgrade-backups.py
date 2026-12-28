"""Exercise the actual upgrade layout checks in a disposable host directory."""
from pathlib import Path
import hashlib
import os
import subprocess
import tempfile

template = Path('compat/upgrade.sh.in').read_text()
functions = template[:template.index('case "${1:-}" in')]
fixture = '''
digest(){ sha256sum "$1" | cut -d ' ' -f1; }
die(){ echo "$*" >&2; exit 1; }
validate_layout(){
    old=$(digest "$STAGE/x520.sha256")
    series=190
}
check_private(){ plain_dir "$1" && [ "$(stat -c %a "$1")" = 700 ] || die 'Unsafe backup'; }
entries(){
    item=linux/profile
    original=$OLD_PROFILE
    target=$NEW_PROFILE
    path=$STAGE/$item
    "$1"
}
check_layout
printf '%s\n%s\n' "$backup" "$resuming"
'''

def sha(content):
    return hashlib.sha256(content.encode()).hexdigest()

with tempfile.TemporaryDirectory() as temp:
    stage = Path(temp)
    manifest = stage / 'x520.sha256'
    path = stage / 'linux/profile'
    path.parent.mkdir()
    manifest.write_text('current old version')
    path.write_text('original')
    legacy = stage / '.oe-before-18'
    legacy.mkdir(mode=0o700)
    (legacy / 'linux').mkdir()
    (legacy / 'x520.sha256').write_text('much older version')
    (legacy / 'linux/profile').write_text('older profile')
    index = sha('target manifest')
    backup = stage / f'.oe-before-{sha(manifest.read_text())}-{index}'

    def inspect():
        return subprocess.run(['sh','-ec',functions+fixture], capture_output=True,
                              text=True, env={**os.environ,'STAGE':str(stage),
                              'INDEX':index,'OLD_PROFILE':sha('original'),
                              'NEW_PROFILE':sha('new')})

    result = inspect()
    assert result.returncode == 0 and result.stdout.splitlines() == [str(backup), '0'], result
    assert (legacy / 'linux/profile').read_text() == 'older profile'
    path.write_text('new')
    assert inspect().returncode != 0, 'Unbacked partial upgrade accepted'
    backup.mkdir(mode=0o700)
    (backup / 'linux').mkdir()
    (backup / 'x520.sha256').write_bytes(manifest.read_bytes())
    (backup / 'linux/profile').write_text('original')
    result = inspect()
    assert result.returncode == 0 and result.stdout.splitlines() == [str(backup), '1'], result
    (backup / 'linux/profile').write_text('corrupt')
    assert inspect().returncode != 0, 'Corrupt backup accepted'
    alternate = sha('another target manifest')
    index = alternate
    (legacy / 'x520.sha256').write_bytes(manifest.read_bytes())
    (legacy / 'linux/profile').write_text('original')
    result = inspect()
    assert result.returncode == 0 and result.stdout.splitlines() == [str(legacy), '1'], result
print('PASS earlier backup preserved, partial update guarded, versioned and legacy resume verified')
