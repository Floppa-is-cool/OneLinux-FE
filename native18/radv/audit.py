"""Run from native18/radv. No device or root required."""
import hashlib
import io
import tarfile
import json
import os
import subprocess as sp
import sys
import zipfile
from pathlib import Path
from unittest.mock import patch
import diagnose

def sha(data):
    return hashlib.sha256(data).hexdigest()

with patch.dict(os.environ, LIBGL_ALWAYS_SOFTWARE='1', GALLIUM_DRIVER='llvmpipe',
                VK_ICD_FILENAMES='wrong', VK_INSTANCE_LAYERS='bad'):
    env=diagnose.environment()
    assert env['GALLIUM_DRIVER']==env['MESA_LOADER_DRIVER_OVERRIDE']=='zink'
    assert env['LIBGL_KOPPER_DISABLE']=='false' and env['LIBGL_KOPPER_DRI2']=='true'
    assert not {'VK_ICD_FILENAMES','VK_INSTANCE_LAYERS','LIBGL_ALWAYS_SOFTWARE'} & env.keys()
sys.path.insert(0,'out')
import selector
with patch('os.getuid',return_value=12000),patch('os.chdir'),patch.object(selector,'check_render_node'), \
     patch.object(diagnose,'presentation') as present,patch.object(diagnose,'check') as check:
    diagnose.main('device')
    assert check.call_count==2 and check.call_args.args[1]=='PASS device'
    check.reset_mock()
    check.side_effect=[None,None,None,RuntimeError('compute failure')]
    try:
        diagnose.main('x11')
    except RuntimeError as err:
        assert str(err)=='compute failure'
    else:
        raise AssertionError('continued after failure')
    assert check.call_count==4 and not present.called

with zipfile.ZipFile(sys.argv[1]) as apk:
    prefix='assets/radv/out/'
    manifest=apk.read(prefix+'SHA256SUMS')
    assert sha(manifest).encode() in apk.read('assets/radv/run.sh')
    assert apk.read('assets/radv/run.sh')==Path('run.sh').read_bytes()
    for line in manifest.decode().splitlines():
        digest,name=line.split('  ')
        data=apk.read(prefix+name)
        assert data==Path('out',name).read_bytes() and sha(data)==digest,name
        if data.startswith(b'\x7fELF'):
            assert data[4:6]==b'\x02\x01' and data[18:20]==b'\xb7\x00'
    # Both the diagnostic and the full desktop must receive the updated probes.
    stage=apk.read('assets/x520/linux/radv.payload')
    with tarfile.open(fileobj=io.BytesIO(stage),mode='r:gz') as archive:
        for name in ('stage2_compute','stage3_graphics','stage4_zink','live',
                     'libgallium-26.1.0.so','libEGL.so.1','libGL.so.1','libGLESv2.so.2',
                     'libGLESv1_CM.so.1','Mesa-X11.txt','libvulkan_radeon.so','radeon_xclipse_icd.aarch64.json'):
            assert archive.extractfile(name).read()==apk.read(prefix+name),name
    assert apk.read('assets/x520/linux/selector.py')==apk.read(prefix+'selector.py')
    assert b'OE_GPU Zink XImage' in apk.read(prefix+'libgallium-26.1.0.so')
    print('PASS matching desktop and diagnostic probes, selector and ICD')
    assert sha(apk.read(prefix+'libvulkan_radeon.so'))=='e48b7e67923c4a0f22ccdca75c3bb8dc832333604758afaf2946ab6466d28c94'
    assert json.loads(apk.read(prefix+Path(env['VK_DRIVER_FILES']).name))['ICD']['library_path']=='/tmp/radv/libvulkan_radeon.so'
    assert any(b'Lcom/fahadali/oneos/ui/RadvDiagnostic;' in apk.read(n)
               for n in apk.namelist() if n.endswith('.dex'))
sp.run(['sh','-n','run.sh'],check=True)
print('PASS APK, AArch64 probes, isolated ICD, environment and mocked first-error stop')
