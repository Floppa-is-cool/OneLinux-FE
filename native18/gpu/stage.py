from pathlib import Path
import shutil
g=Path('gpu')
l=Path('stage/linux')
shutil.copyfile('guest/power.py',l/'fe-power.py')
shutil.copyfile('guest/input.py',l/'fe-input.py')
base=(g/'desktop.base').read_text()
s=base[:base.index('def choose(')]+base[base.index('def report()'):]
s=s[:s.index('        env,output=choose(')]+s[s.index('        os.execvp('):]
(l/'fe-desktop.py').write_text(s)
s=(g/'pantheon.base').read_text().replace('/usr/local/lib/desktop.py','/tmp/fe-desktop.py')
s=s.replace('export GDK_BACKEND=x11 GSK_RENDERER=cairo LP_NUM_THREADS=3','''export GDK_BACKEND=x11 LP_NUM_THREADS=3
if [ "$GALLIUM_DRIVER" = virpipe ] || [ "$GALLIUM_DRIVER" = radeonsi ] || [ "$GALLIUM_DRIVER" = zink ]; then export GSK_RENDERER=gl; else export GSK_RENDERER=cairo; fi''')
s=s.replace('XDG_DATA_DIRS=/usr/local/share:', 'XDG_DATA_DIRS=/run/one-elementary:/usr/local/share:')
(l/'fe-pantheon.sh').write_text(s)
shutil.copyfile('guest/install-flatpak-apps',l/'install-flatpak-apps')
for file in Path('guest/shortcut').iterdir():
    if file.is_file():shutil.copyfile(file,l/file.name)
shutil.copyfile('app-linux/app/src/main/assets/home/assets/one-ui-home.png',l/'one-ui-home.png')
shutil.copyfile('app-linux/app/src/main/assets/home/assets/dome.jpg',l/'dome.jpg')
for f in (g/'shaders').glob('*.frag'):shutil.copyfile(f,l/f.name)
s=Path('guest/session.py').read_text().replace("        desk=sp.Popen(['/usr/local/bin/pantheon-session'])","""        from selector import activate
        activate(run)
        desk=sp.Popen(['/bin/sh','/tmp/fe-pantheon.sh'])""")
assert s.count('activate(run)')==1
(l/'fe-session.py').write_text(s)
for n in ('selector.py','render_check.py','native_x540.py'):shutil.copyfile(g/n,l/n)
s=Path('guest/panel.py').read_text().replace("label('Pantheon   ·   ARM64   ·   Software rendering')","""import os
label('Pantheon   ·   ARM64   ·   '+('Xclipse 540 via RADV + Zink' if os.getenv('GALLIUM_DRIVER')=='zink' else 'Xclipse 540 via RadeonSI • X11 copy' if os.getenv('GALLIUM_DRIVER')=='radeonsi' else 'Xclipse 540 via VirGL' if os.getenv('GALLIUM_DRIVER')=='virpipe' else 'llvmpipe software rendering'))""")
(l/'fe-panel.py').write_text(s)
s=(l/'fe-session.py').read_text().replace('/opt/fe/panel.py','/tmp/fe-panel.py')
(l/'fe-session.py').write_text(s)
