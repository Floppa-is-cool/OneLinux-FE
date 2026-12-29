"""Static checks, not Android instrumentation."""
import re,zipfile,xml.etree.ElementTree as ET
from pathlib import Path
src=Path('app-linux/app/src/main')
ui=src/'java/com/fahadali/oneos/ui'
android='{http://schemas.android.com/apk/res/android}'
manifest=ET.parse(src/'AndroidManifest.xml')
activities={a.get(android+'name'):a for a in manifest.iter('activity')}
assert [n for n,a in activities.items() if a.get(android+'exported')=='true']==['com.fahadali.oneos.ui.LauncherActivity']
def viewids(variant,name):
 path=src/'res'/variant/(name+'.xml')
 if not path.exists():path=src/'res/layout'/(name+'.xml')
 views={}
 for v in ET.parse(path).iter():
  if v.tag=='include': views.update(viewids(variant,v.get('layout').split('/')[1]))
  if v.get(android+'id'):views[v.get(android+'id').split('/')[1]]=v.tag
  if v.tag.startswith('com.fahadali.'):assert (ui/(v.tag.rsplit('.',1)[1]+'.kt')).is_file()
 return views
screens={
 'OnboardingActivity':'activity_onboarding oneos_row',
 'SystemsActivity':'activity_systems systems_screen systems_card',
 'SetupProgressActivity':'activity_setup_progress setup_progress_screen setup_step',
 'EnvironmentActivity':'activity_environment',
 'SwitchConfirm':'dialog_switch home_way_tile home_switch_ack',
 'BootProgressActivity':'activity_boot_progress',
 'GapSplashActivity':'splash_gap',
 'Cards':'oneos_row oneos_check_tile oneos_card_section'
}
for variant in ['layout','layout-w600dp-h480dp']:
 for kt,layouts in screens.items():
  ids={}
  for l in layouts.split():ids.update(viewids(variant,l))
  source=(ui/(kt+'.kt')).read_text()
  used=set(re.findall(r'(?<!\.)R\.id\.(\w+)',source))
  optional={'environment_toolbar_layout' if variant!='layout' else 'environment_toolbar'}
  assert used-ids.keys()<=optional,(kt,variant,used-ids.keys())
  if kt=='EnvironmentActivity':assert {'environment_toolbar','environment_toolbar_layout'} & ids.keys()
 print('PASS',variant,'activity and included layout IDs')
z=zipfile.ZipFile('app-linux/app/build/outputs/apk/debug/app-debug.apk')
helper=z.read('assets/root/oneos_linux_root.sh').decode()
component=re.search(r'ONEOS_SPLASH_COMPONENT=([^ ]+)',helper)[1]
package,name=component.split('/')
assert package=='com.oneos.linux.x520.nativeport.alpha3' and name=='com.fahadali.oneos.ui.GapSplashActivity'
assert activities[name].get(android+'exported')=='false'
assert helper.index('echo "OK:preflight"; exit 0') < helper.index('nsenter -t 1 -m')
assert 'ONEOS_RETURN_MODE=inplace' in helper
assert z.read('assets/stage.sha256')==(src/'assets/stage.sha256').read_bytes()
assert not any(f.endswith('/oneos_switch.sh') for f in z.namelist())
dex=b''.join(z.read(n) for n in z.namelist() if re.fullmatch(r'classes\d*.dex',n))
for n in activities:
 n=package.rsplit('.x520',1)[0]+n if n.startswith('.') else n
 assert ('L'+n.replace('.','/')+';').encode() in dex,n
print('PASS packaged DEX includes all activities, private splash component matches, preflight precedes dispatch')
for path in list((src/'assets/home').rglob('*'))+[src/'assets/native.js']:
 if path.is_file():assert z.read(path.relative_to(src).as_posix())==path.read_bytes(),path
print('PASS APK home bytes and native bridge match project')
